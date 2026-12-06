"""Box 689: documentary review of Hollywood employment, earlier duty and parallel filings."""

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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES

DATE, BOX, P = "2026-12-06", 689, "b1425-box689-"
OUT = ROOT / f"research/evidence-box689-closeout_batch-1425_{DATE}.json"
U, H, CONF, PR, X = "unresolved", "high_confidence", "confirmed", "probable", "conflicting"
ID, DONE, VER, OCC, CON = "needs_identity_review", "completed", "verified_employer_found", "occupation_only_found", "conflicting_sources"
BUDD = ("Dartmouth's authority record identifies Budd Wilson Schulberg by the indexed birth name Seymour Wilson "
        "and links his studio career to later Navy and OSS service. His signed alumni essay separates student-era writing, "
        "paid Selznick duties and the 1939 Wanger appointment. Dartmouth's 1941 account and the Los Angeles Times independently "
        "identify Goldwyn as a producer for whom he worked. The role dates are not an exact studio-to-Navy transition.")
STUART = ("The exact initialized name, Marine rank, documented newspaper work and wartime OSS film service identify this "
          "filing. The Washington Post and the Marine Corps Association distinguish his University of Chicago studies from both "
          "the paid reporting job and subsequent military service.")
SCHUKRAFT = ("The official Army history names First Lieutenant Robert E. Schukraft commanding a detachment at Fort Hunt "
             "in October 1939. The congressional affidavit links the same officer to later pre-Pearl Harbor Signal Intelligence "
             "Service duty. This narrows earlier military chronology, not an OSS transfer.")
IGNAC = ("NARA Entry 220 has an exact rare first and last name and a 1943–44 reporting chronology involving Hungary and Sweden. "
         "Archival scholarship identifies a Hungarian-language journalist of the same name, with 1939 work in Oslo and "
         "1941–44 Hungarian affairs work in the United States. The middle initial and a direct linkage of the journalist, "
         "WN#25798 and the personnel jacket are still unverified. Earlier civic roles are qualified candidate evidence only.")

# PDF position: indexed name, grade, prior outcome/attempts, reviewed identity/outcome, context, assessment, follow-up, variants.
ROWS = {
    (415,26):("Ellsworth F Schug","S/SGT",ARCHIVE,2,U,ARCHIVE,(),
        "The complete and literal Army checks miss. The 1932 civic-news namesake has neither a linked wartime identity nor a dated employer.",
        "Verify a signed field, first posting and earlier paid work.",None),
    (415,27):("Robert E Schukraft","LT COL",DONE,2,CONF,DONE,("armyhistory","affidavit","asahistory"),SCHUKRAFT,
        "Find the signed orders for his date of departure from Fort Hunt, later assignments, and first OSS attachment.",None),
    (415,28):("Seymour W Schulberg","LT JG",VER,1,H,VER,
        ("dartmouth","alumni1947","autobio","ransom","lardner","winter","wanger","handlist","latimes","city"),
        BUDD,"Check the Goldwyn contract and the exact Columbia/RKO and Naval Reserve dates; multiple firms are documented, but the final paid appointment remains unranked.",
        ["Budd Schulberg","Budd Wilson Schulberg","Seymour W. Schulberg","Seymour Wilson Schulberg"]),
    (415,29):("Stuart H Schulberg","S/SGT",VER,1,H,VER,("post","leatherneck"),STUART,
        "Find dated newspaper staff or byline records, his college enrollment and signed Marine reporting orders.",None),
    (415,30):("Charles J Schuler","",ARCHIVE,2,U,ID,(),
        "A shortened comparison misses and two literal Army candidates lack a bridge to the unranked filing.",
        "Locate the signed full identifier and independent wartime appointment.",None),
    (415,31):("Eric T Schuler","P-3",ARCHIVE,2,U,ID,(),
        "Prior Ithaca directory sightings did not supply an employer or corroborate the P-3 appointment. The grade is preserved as printed.",
        "Check the signed civilian appointment and match a prior employer before using any directory identity.",None),
    (415,32):("Preston R Schuler","T/5",ARCHIVE,2,H,TEMPORAL,(),
        "An exact nonshared field and the only literal lead identify the August 1943 regular intake; no occupation label was validated for the civilian field.",
        "Find named civilian work and separate posting or OSS orders.",None),
    (415,33):("Beatrice B Schulman","CAF-3",ARCHIVE,2,U,ARCHIVE,(),
        "No exact-name source establishes the signed civilian filing or earlier office; an initialized name or familiar surname is insufficient.",
        "Check the civilian personnel jacket for the appointing agency and dated earlier work.",None),
    (415,34):("Ira J Schulman","T 5",ARCHIVE,2,H,TEMPORAL,(),
        "The exact nonshared field selects February 1943 regular intake and a combined accountants and auditors category.",
        "Identify the actual job, employer and first military posting.",None),
    (415,35):("Walter F. L. Schulte","CPL",ARCHIVE,2,U,ARCHIVE,(),
        "The complete and literal comparisons miss. The two punctuated middle initials are retained and a namesake obituary does not bridge the chronology.",
        "Check the signed full name, first assignment and earlier work statement.",None),
    (415,36):("Audrey B Schultz","",ARCHIVE,2,U,ID,(),
        "This unranked filing remains distinct from the CAF-3 Audrey B. Schulz. A shared box and compatible names do not prove a duplicate.",
        "Compare the signed appointments for both spellings before transferring a name, rank, or job.",None),
    (415,37):("Carl W Schultz","T/4",ARCHIVE,2,U,ID,(),
        "The complete comparison misses while six literal Army candidates lack an independently corroborated bridge.",
        "Check the signed full field, wartime grade and earliest dated posting.",None),
    (415,38):("Curtis C Schultz","T/4",ARCHIVE,2,H,TEMPORAL,(),
        "Only this filing has a name-and-field Army match, February 1943 regular intake. No usable civilian category is established.",
        "Verify the dated first posting and civilian employer; do not use the second filing's conflicting Army card.",None),
    (415,39):("Curtis C Schultz","T/5",ARCHIVE,2,X,CON,(),
        "The separate nonshared field returns a substantively different initialized name on a December 1942 reserve card; the literal Curtis lead does not match that field.",
        "Compare the original signed field and rank with the separate T/4 jacket before assigning any date or employer.",None),
    (415,40):("Ignac G Schultz","",ARCHIVE,1,PR,ID,("entry220","miklos","simon"),IGNAC,
        "Inspect Entry 220 WN#25798 and Box 689 for an exact middle initial and dated appointment. Do not infer an employer or salary from the reports or civic roles.",None),
    (415,41):("John W Schultz","PVT",ARCHIVE,2,U,ID,(),
        "The exact Army comparison misses; ten literal candidates do not resolve the private's identity.",
        "Verify a signed field and independent unit or locality before using any date or occupation.",None),
    (415,42):("Robert A Schultz","PVT",ARCHIVE,2,H,OCC,(),
        "The full field selects one of 24 literal Army leads, March 1941 regular intake and a meatcutters group that excludes slaughtering and packing houses.",
        "Identify the named shop and first assignment; the category does not establish retail ownership or a named employer.",None),
    (415,43):("Thelma C Schultz","CAF-4",ARCHIVE,1,U,ARCHIVE,(),
        "No contemporaneous civilian appointment ties this initialized CAF-4 filing to an earlier office or named employer.",
        "Check the personnel appointment and any prior employer under a verified name variant.",None),
    (415,44):("William J Schultz","PVT",ARCHIVE,2,H,TEMPORAL,(),
        "The full field selects one of 26 literal Army leads: May 1943 intake and a combined drivers and chauffeurs group.",
        "Document the actual occupation, named carrier or employer, and first active assignment.",None),
    (415,45):("Audrey B Schulz","CAF-3",ARCHIVE,2,U,ID,(),
        "The civilian-graded Schulz filing is separately preserved. The unranked Schultz spelling does not establish shared identity.",
        "Compare the signed prewar history and wartime appointment with the alternate filing.",None),
    (415,46):("Bernard G Schulz","",ARCHIVE,2,U,ARCHIVE,(),
        "The bare-grade filing lacks an independent name-and-agency bridge or a bounded literal card.",
        "Find a signed appointment and a second independent discriminator before using namesakes.",None),
    (416,1):("Ernest C Schulz","PFC",ARCHIVE,4,H,OCC,(),
        "The exact field and only literal match date September 1941 regular intake and the stock clerks category.",
        "Find the named store or business and effective first military orders without assuming the variant Schultz.",None),
    (416,2):("Marjorie M Schulz","CAF-5",ARCHIVE,2,U,ID,(),
        "A prior Navy namesake spells the surname Schultz. Neither Navy rating nor a loose spelling match bridges this CAF-5 filing.",
        "Verify the signed civil appointment and documented name variant or branch before assigning the Navy lead.",None),
    (416,3):("Gordon Schulze","",ARCHIVE,2,U,ARCHIVE,(),
        "The initialized and bare-name comparisons provide no complete or independently linked Army card.",
        "Find the signed full name, jurisdiction and earlier work or service; preserve the final e.",None),
}
CARDS = {
    (415,32):("name_agrees","140843","174",ENTRY),(415,34):("name_agrees","110243","001",ENTRY),
    (415,38):("name_agrees","240243","992",ENTRY),(415,39):("name_conflict","101242","157",RES),
    (415,42):("name_agrees","190341","758",ENTRY),(415,44):("name_agrees","190543","736",ENTRY),
    (416,1):("name_agrees","150941","138",ENTRY),
}
MISSES={(415,r) for r in (26,35,37,41)}
SHORT={(415,30)}
LITERAL={(415,r):n for r,n in {30:2,32:1,34:1,37:6,38:1,39:1,41:10,42:24,44:26}.items()}|{(416,1):1}
CODES={
    (415,34):(170,"Accountants and auditors"),
    (415,42):(174,"Meatcutters, except in slaughtering and packing houses"),
    (415,44):(174,"Chauffeurs and drivers: bus, taxi, truck, and tractor"),
    (416,1):(171,"Clerks, stock"),
}


def verify(db,archive):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(*pos,*entry[:2],"","230/86/40/03") for pos,entry in ROWS.items()]
    for positions in ((36,45),(38,39)):
        rows=db.execute("""SELECT l.person_id,r.serial_number_normalized FROM source_records r
            JOIN person_source_links l USING(source_record_id)
            WHERE r.source_page=415 AND r.source_row_number IN (?,?)""",positions).fetchall()
        assert len({pid for pid,_ in rows})==2
        if positions==(38,39):
            assert all(number for _,number in rows) and len({number for _,number in rows})==2
    ids,indexed=plan(db,415,416,True)
    selected={k:(v["page"],v["row"]) for k,v in indexed.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|MISSES|SHORT
    assert all(not indexed[k]["shared_identifier"] and indexed[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if pos in SHORT else "exact_eight_digit") for k,pos in selected.items())
    hits={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in hits
            hits[pos]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert hits==CARDS
    raw=db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
      coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    probes={}
    for offset in (0,12):
        probes.update(scan_name_leads_bounded(archive,{f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
             for p,r,s,f,m,x,v in raw[offset:offset+12]}))
    assert not any(v.saturated for v in probes.values())
    assert {tuple(map(int,k.split(":"))):len(v.leads) for k,v in probes.items() if v.leads}==LITERAL


def bibliography(page,p):
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,p,page,min(r for pg,r in ROWS if pg==page),BOX),
               locator=f"Printed p. {page}, rows {'26–46' if page==415 else '1–3'}; Box 689 at 230/86/40/03"),
          dict(army,key=p+"army",locator="Box 689 row-specific exact-field and bounded literal comparisons; protected fields withheld"),
          dict(tech,key=p+"tech",locator="PDF images 44–46, regular versus reserve layout and civilian code")]
    for pg in sorted({pg for pos,(pg,_) in CODES.items() if pos[0]==page}):
        labels=", ".join(label for pos,(n,label) in CODES.items() if pos[0]==page and n==pg)
        docs.append(dict(code,key=p+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {labels}"))
    if page!=415:
        return docs
    previous={}
    for filename in ("evidence-field-photographic-and-media_batch-039_2026-07-29.json",
                     "evidence-page415-schuetz-schulz-review_batch-851_2026-10-16.json"):
        previous.update({d["key"]:d for d in json.loads((ROOT/"research"/filename).read_text(encoding="utf-8"))["sources"]})
    for new,key in (
        ("dartmouth","dartmouth-budd-schulberg-authority"),("alumni1947","dartmouth-alumni-budd-schulberg-april-1947"),
        ("affidavit","congress-schukraft-b851"),("asahistory","nsa-schukraft-b851"),
        ("post","washington-post-stuart-schulberg-obituary-1979"),("leatherneck","marine-corps-association-stuart-schulberg-2017"),
    ):
        item=dict(previous[key],key=p+new)
        if new=="post":
            item.update(publication_record_date="1979-06-30",archival_identifier="The Washington Post, obituary, June 30, 1979",
                        locator="Opening biographical paragraphs, college attendance and earlier newspaper employment")
        if new=="alumni1947":
            item.update(locator="Biographical note below the essay (following the rule), previous education and career")
        docs.append(item)
    docs.extend([
        source(p+"armyhistory","https://history.army.mil/Portals/143/Images/Publications/Publication%20By%20Title%20Images/S%20PDF/signal-corps-2.pdf#page=353",
               "The Signal Corps: The Outcome","George Raynor Thompson and Dixie R. Harris","U.S. Army Center of Military History","1966",
               "Printed p. 334; Fort Hunt detachment, October 1939",A),
        source(p+"autobio","https://archive.dartmouthalumnimagazine.com/article/1982/11/1/to-screenwriting-born",
               "To Screenwriting Born","Budd Schulberg","Dartmouth Alumni Magazine","1982-11",
               "First-person paragraphs on graduating in 1936, paid Selznick story work and promotion, then Wanger hiring and rehiring",B),
        source(p+"wanger","https://www.library.dartmouth.edu/digital/digital-collections/dartmouth-winter-carnival-posters/the-disenchanted-in-hanover",
               "The Disenchanted in Hanover",None,"Dartmouth Libraries",None,
               "1939 production chronology, employment and rehiring of Schulberg",B),
        source(p+"handlist","https://www.dartmouth.edu/library/rauner/exhibits/handlists/Fitzgeraldlostweekend.pdf#page=1",
               "Fitzgerald's Lost Weekend: Winter Carnival 1939",None,"Rauner Special Collections Library, Dartmouth College",None,
               "Case 1, item 1, January 25, 1939 Wanger script from the Budd Schulberg Papers; Case 3, later production script",B),
        source(p+"winter","https://catalog.afi.com/Film/8593-WINTER-CARNIVAL",
               "Winter Carnival (1939)",None,"American Film Institute Catalog of Feature Films","1939",
               "Writers, production company and History section; original cutting continuity supplied credits",B),
        source(p+"ransom","https://research.hrc.utexas.edu/fasearch/findingaid.cfm?eadid=00671",
               "David O. Selznick: An Inventory of His Papers at the Harry Ransom Center",None,"University of Texas at Austin",None,
               "Indexed correspondents: Budd Schulberg; papers to consult for dates rather than proof of a dated appointment",B),
        source(p+"lardner","https://publishing.cdlib.org/ucpressebooks/public/book/backstory-3-interviews-with-screenwriters-of-the-60s.html",
               "Backstory 3: Interviews with Screenwriters of the 60s","Patrick McGilligan (editor); Ring Lardner Jr. (interviewee)",
               "University of California Press","1997","Lardner interview, recollection of working with the Selznick reader on A Star Is Born",B),
        source(p+"latimes","https://www.latimes.com/archives/la-xpm-2009-aug-06-me-budd-schulberg6-story.html",
               "A man Hollywood hated and hailed","Dennis McLellan","Los Angeles Times","2009-08-06",
               "Obituary career chronology: 1941 screenwriting for Goldwyn and earlier Paramount publicity work",C),
        source(p+"city","https://catalog.afi.com/Film/358-CITY-WITHOUT-MEN",
               "City Without Men (1943)",None,"American Film Institute Catalog of Feature Films","1943",
               "History, June 1942 transfer of story rights from Goldwyn to Columbia; context, not payroll evidence",B),
        dict(source(p+"entry220","https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-220.html",
               "Records of the Office of Strategic Services (RG 226): Entry 220",None,"National Archives and Records Administration",None,
               "Entry for Ignac Schultz: ca. March 1943–September 1944; middle initial and dates of employment not given",A),
             archival_identifier="RG 226, Entry 220, WN#25798"),
        source(p+"miklos","https://forumszemle.eu/2024/04/03/aktivizmus-barmilyen-iranyba-vazlat-schultz-ignac-masodik-vilaghaboru-alatti-tevekenysegerol/",
               "Aktivizmus bármilyen irányba: Vázlat Schultz Ignác második világháború alatti tevékenységéről",
               "Dániel Miklós","Fórum Társadalomtudományi Szemle","2024",
               "Vol. 26, no. 1, pp. 75–98; pp. 76–78 and 91–92 on name variants, exile and dated civic roles; DOI 10.61795/fssr.v26y2024i1.04",C),
        source(p+"simon","https://www.historickycasopis.sk/pdf/Historicky_casopis_3_2009.pdf#page=109",
               "Zabudnutí aktivisti: Príspevok k dejinám maďarských politických strán v medzivojnovom období",
               "Attila Simon","Historický časopis","2009","Vol. 57, no. 3, printed p. 519, note 33; earlier public office, not used for migration chronology",C),
    ])
    return docs


def orgs(db,page,p):
    out=[existing_org(db,p+"army",ARMY_ID)]
    if page==415:
        for key,oid in (
            ("selznick","4e64f516-3351-51bf-9630-6b669a40af76"),
            ("goldwyn","1dab67df-b43c-5699-afd7-51333b3fb852"),
            ("paramount","95fa3b54-ac96-548a-95a4-f85449c459f4"),
            ("dartmouth","876621b2-b018-55a7-800e-242fe98b2deb"),
            ("uchicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),
        ):
            out.append(existing_org(db,p+key,oid))
        for key,name,historical,typ,sector,city,region,country,notes in (
            ("fort","2d Signal Service Company detachment at Fort Hunt","Fort Hunt detachment",
             "Army detachment","military",None,"Virginia","United States","Named for the parent Army company and posting in the official chronology; distinct from a later Signal Intelligence Service role."),
            ("wanger","Walter Wanger Productions, Inc.","Walter Wanger Productions, Inc.",
             "motion picture production company","journalism_and_media",None,None,"United States","AFI gives the period company name. Do not identify the separate distributor as the employer."),
            ("chamber","Chamber of Deputies of the Czechoslovak National Assembly","Chamber of Deputies (Czechoslovakia)",
             "historical legislature","federal_government","Prague",None,"Czechoslovakia","Historical elected office, not an assumed employment contract or a current Czech institution."),
            ("association","American Association of Hungarians from Czechoslovakia","Csehszlovákiai Magyarok Amerikai Szervezete",
             "émigré civic association","labor_nonprofit_and_religion","New York","New York","United States","English label translated from the study; the study also uses Amerikai Egyesülete. Distinct from the later Democratic Hungarians organization."),
        ):
            out.append(dict(key=p+key,canonical_name=name,historical_name=historical,organization_type=typ,
                            sector=sector,city=city,state_or_region=region,country=country,normalization_notes=notes))
    return out


def roles(pos):
    if pos==(415,27):
        return [result("fort","Fort Hunt detachment","Army detachment commander at Fort Hunt","military_assignment","high",A,
            "Posting attested in October 1939; end date not given",EARLY,
            "The official Army history identifies Schukraft leading the detachment that arrived at Fort Hunt in October 1939.",
            "A dated earlier posting, not a civilian job or a direct OSS transition.",("armyhistory",),("affidavit","asahistory"),
            start="1939-10",location=(None,"Virginia","United States"))]
    if pos==(415,28):
        return [
            result("selznick","Selznick's story department","Junior screenwriter","employment","high",B,
                "First-person account places the promotion about six months after entry following his 1936 graduation; exact dates unknown",EARLY,
                "Schulberg recalls promotion from reader to paid junior writer in the Selznick story department.",
                "Lardner remembers their joint script work. Reader and junior writer were distinct duties with the same employer; this was not the final civilian job.",
                ("autobio",),("dartmouth","lardner","ransom"),field="named",location=("Hollywood","California","United States")),
            result("wanger","Walter Wanger Productions, Inc.","Screenwriter, Winter Carnival","employment","high",B,
                "Dated drafts in 1939; hiring and rehiring documented; contract boundaries not known",EARLY,
                "Schulberg and Dartmouth describe his hiring and rehiring by Wanger. Dated production material and the finished film identify his writing work.",
                "The appointment is supported independently of the film credit. The Wanger company is not the distributor, and the job preceded later studio work.",
                ("autobio","wanger","handlist","winter"),field="named"),
            result("goldwyn","Samuel Goldwyn","Screenwriter for Samuel Goldwyn","employment","high",C,
                "Documented around publication of his first novel in 1941; exact hiring and release dates unknown",EARLY,
                "Dartmouth and the Los Angeles Times identify Goldwyn as his employer around the novel's 1941 publication.",
                "AFI separately traces a project credited to Schulberg from Goldwyn to Columbia in June 1942. The rights sale is not evidence of a continuing contract or the last job.",
                ("dartmouth","latimes"),("city","alumni1947"),field="named",location=(None,"California","United States")),
            result("paramount","Paramount publicity department","Publicity writer","employment","medium",C,
                "Reported by 1931; payroll and tenure not located",EARLY,
                "The Los Angeles Times obituary places young Budd Schulberg in Paramount's publicity department by 1931, writing studio biographies.",
                "This is a specific retrospective report about Budd's own work, not an inference from his father's position. No contemporary appointment has been located.",
                ("latimes",),field="named",location=("Hollywood","California","United States")),
            result("dartmouth","Dartmouth College","Sociology student and student newspaper editor","student","high",B,
                "Degree in 1936; student editorial role attested",EARLY,
                "Dartmouth records his graduation and the contemporary alumni note identifies his student editorship.",
                "Neither attendance nor the student newspaper title establishes a paid Dartmouth appointment.",
                ("dartmouth","alumni1947"),("autobio",),end="1936",location=("Hanover","New Hampshire","United States")),
        ]
    if pos==(415,29):
        return [result("uchicago","University of Chicago","Journalism student before Marine Corps enlistment","student","high",B,
            "Enrolled before wartime enlistment; start date and graduation not established",EARLY,
            "His obituary records attendance. The Marine Corps Association identifies his journalism major and places his departure from the university before enlistment.",
            "This is an educational affiliation, not a university job. The newspaper work and Marine Corps entry remain distinct.",
            ("post","leatherneck"),location=("Chicago","Illinois","United States"))]
    if pos==(415,40):
        uncertainty="The role is documented for the name-matched journalist. The middle initial and the personnel-file bridge remain unresolved."
        return [
            result("chamber","Prague Chamber of Deputies","Elected legislator (candidate identity)","government_assignment","medium",C,
                   "Mandate documented from 1935; ended in October 1938",EARLY,
                   "The two historical studies place the journalist in the Czechoslovak lower house before exile.",
                   uncertainty+" Neither a salaried job nor an immediate OSS predecessor is inferred.",
                   ("simon","miklos"),("entry220",),start="1935",end="1938-10",location=("Prague",None,"Czechoslovakia")),
            result("association","Csehszlovákiai Magyarok Amerikai Szervezete","Co-founder (candidate identity)","professional_affiliation","medium",C,
                   "Co-founded in New York on May 16, 1941; full tenure unknown",EARLY,
                   "The archival study dates the journalist's co-founding of the émigré association to May 1941.",
                   uncertainty+" The association role does not establish paid work.",
                   ("miklos",),("entry220",),start="1941-05-16",location=("New York","New York","United States")),
        ]
    if pos not in CARDS or CARDS[pos][0]!="name_agrees":
        return []
    _,raw_date,_,_=CARDS[pos]
    day=historical_entry_date(raw_date)
    basis=EARLY if day<"1942-06-13" else OPEN
    items=[result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
        "Official regular intake date only",basis,f"The exact-field Army card dates regular intake to {day}.",
        "Intake is not a first posting, commission, or date of first OSS service.",("army","tech"),start=day)]
    if pos in CODES:
        pg,label=CODES[pos]
        items.append(result(None,None,label,"unknown","medium",A,"Civilian category recorded on the Army intake card",basis,
            f"The matched Army card records the civilian category: {label}.",
            "The combined occupational group does not name an employer or establish the last civilian position.",
            ("army",f"code{pg}")))
    return items


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 689 documentary review",
             sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (415,416):
        p=P+f"p{page}-"
        cases={r:(n,BOX,old,count,i,status,alias,match,f"Box {BOX}: {step}",("army",*refs),roles((pg,r)))
               for (pg,r),(n,_,old,count,i,status,refs,match,step,alias) in ROWS.items() if pg==page}
        docs=bibliography(page,p)
        part=assemble(db,started,completed,docs,orgs(db,page,p),cases,prefix=p,reviewer=out["reviewer"],
                      page=page,access_date=DATE)
        # The previous access date remains authoritative where a cited original was not fetched again.
        for item in part["sources"]:
            if item["key"] in {p+"affidavit",p+"asahistory"}:
                item["access_date"]="2026-10-16"
        for row,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            n,_,_,_,identity,_,_,assessment,_,_=ROWS[(page,row)]
            a.update(query_variant_type="box689_documentary_review",
                     query_text=f"{n}: printed filing, bounded literal and protected Army checks, earlier work and official or institutional chronology.",
                     rejection_reasons=assessment,candidate_sources_rejected=int(identity in {U,PR,X} or (page,row) in LITERAL and LITERAL[(page,row)]>1))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument(f"--{key}",type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
