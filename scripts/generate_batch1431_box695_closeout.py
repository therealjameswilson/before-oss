"""Document Box 695's pre-OSS pathways without moving evidence across rows."""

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

BOX, DATE, PREFIX = 695, "2026-12-06", "b1431-box695-"
OUT = ROOT / f"research/evidence-box695-closeout_batch-1431_{DATE}.json"
H,U,P,X = "high_confidence","unresolved","probable","conflicting"
ID,CON,VER,DONE,OCC = ("needs_identity_review","conflicting_sources","verified_employer_found",
                      "completed","occupation_only_found")
BOUNDED,IMMEDIATE = "strongly_date_bounded","explicit_immediate"
SELZ = ("The Smithsonian indexes the interviewee as Peter Howard Selz. His MoMA account names the Brooklyn brewery and recounts "
        "regular Army Signal Corps service before OSS. The university biography identifies his prewar brewery work; no protected-field hit was required for this documentary bridge.")
SEIERSTAD = ("The rare exact name and nonshared Army field align with the sailor profile's Norwegian name and adjacent May 1943 Army dates. "
             "The register dates his last sign-off weeks before both Army milestones; the two dates are retained as differently reported entry milestones.")
SEIFERHELD = ("The Bath thesis independently connects the uncommon exact name to OSS. A contemporary radio-industry notice names David F. Seiferheld "
             "as Short Wave Research treasurer in 1941; neither the notice nor the later account establishes payroll, a last job or an OWI transfer date.")
SEIPLE = ("The upper filing's exact nonshared field matches a Robert N. Seiple card. The lower filing has a different shortened printed field; "
          "its padded comparison misses. One literal Army lead is not evidence that the lower jacket belongs to the card holder.")

# Name, prior attempt count, new identity/status, evidence, next action, supplementary sources.
ROWS = {
    (418,39):("Elvin A Seidner",5,U,ID,"The short padded comparison misses; one full-name lead does not independently identify the lieutenant.",
              "Find the signed full field and commission record before assigning intake or employment.",()),
    (418,40):("Alf Seierstad",6,H,DONE,SEIERSTAD,"Locate the engagement contract, vessel payroll and first Army-to-OSS order; do not treat owner and operator as interchangeable.",("seafarer","new-zealand")),
    (418,41):("David Seiferheld",5,H,OCC,SEIFERHELD,"Seek a named textile employer and dated appointment records; distinguish the separately attested nonprofit offices.",("bath","broadcasting")),
    (418,42):("Allen J Seilheimer",5,H,OCC,"The matching protected card dates April 1942 intake and records general farm labor, not a specific owner or farm.",
              "Locate a dated named farm employer and the first posting.",()),
    (418,43):("Robert N Seiple",5,H,TEMPORAL,SEIPLE,"Locate the signing date, printing employer and first posting; keep the next filing independent.",()),
    (418,44):("Robert N Seiple",5,U,ID,SEIPLE,"Compare the two original folders and written fields before resolving a possible duplicate.",()),
    (418,45):("Melita U Seipp",5,U,ARCHIVE,"The initialized name lacks an independent wartime identity bridge and the printed row has no protected field.",
              "Read the full middle name, wartime appointment and earlier job from the original application.",()),
    (418,46):("Max Seitelman",5,H,OCC,"The exact nonshared card dates July 1941 Army entry and an actors-and-actresses occupational group.",
              "Find dated cast or payroll records that name the same person and employer.",()),
    (419,1):("Albert B Seitz",3,H,ARCHIVE,"Official National Park Service histories identify the initialized Army officer and establish an OSS training role by late 1942, not his predecessor assignment.",
             "Find a pre-OSS Army officer register entry, commission and first transfer; no civilian employer is established.",("seitz-training","oss-europe")),
    (419,2):("Marguerite Seitzer",1,H,DONE,"The obituary explicitly puts State Department work before OSS. Without personnel records the effective date, bureau and any intervening duty are not known.",
             "Preserve the qualified government pathway; consult State Department appointment records and the Box 695 folder.",("seitzer-obit",)),
    (419,3):("John Sekela",1,U,ID,"A single exact literal Army lead has no protected link or second corroborating identifier.",
             "Find an independent branch, full name, locality or pre-service employer before matching.",()),
    (419,4):("David S Seki",1,U,ARCHIVE,"Similar Seki profiles and language-service collections do not link this initialized filing to a dated appointment.",
             "Find a field or full middle name that links the individual to recruitment and earlier employment.",()),
    (419,5):("Carl A Selby",1,U,ID,"The protected comparison misses. The one literal Army lead cannot explain the field mismatch or prove the date.",
             "Compare the original field and corporal grade before assigning the candidate.",()),
    (419,6):("George R Selby",1,H,OCC,"A matching nonshared card dates January 1941 intake and records a draftsmen category.",
             "Find a named drafting office, discipline and earlier appointment before publishing an employer.",()),
    (419,7):("Harvey T Selee",1,X,CON,"The shared identifier returns the differently spelled Harvey T. Solee reserve record. This conflict does not assign the other record's chronology.",
             "Read both jackets and confirm the original spelling and dated assignment; do not merge on a shared field.",()),
    (419,8):("George J Seleno",1,H,ARCHIVE,"The exact matching card is dated November 1945, after the OSS closed. It does not place the beverage-production category before OSS.",
             "Locate the first OSS posting and a dated earlier employer; check reentry or successor-service context privately.",("army",)),
    (419,9):("Joseph M Self",1,H,TEMPORAL,"The exact nonshared Army field agrees with the initialized name; the Army card additionally prints Jr. Farm-hands classification names no farm.",
             "Verify the suffix on the signed OSS application and locate the earlier employer and first posting.",()),
    (419,10):("Phoehem Selig",1,U,ARCHIVE,"Phoehem is the printed reading. Bounded variants did not yield a reliable identity and no correction is supported.",
              "Inspect the original jacket for a signed name or transliteration and a dated affiliation.",()),
    (419,11):("Harold S Seligmann",1,H,TEMPORAL,"The exact full initialized match dates July 1943 intake and codes a broad residual management category.",
              "Find the named business and first posting; do not assign Herbert's separate news career.",()),
    (419,12):("Herbert Seligmann",1,P,ID,"NYPL documents Herbert J. Seligmann's earlier work and a contemporary byline dates his JTA post. The article mentions OSS records but not his employment by OSS. The bare index name and one literal Army lead do not establish the match.",
              "Find an independent OSS personnel or wartime correspondence link before attaching the journalist's career.",("nypl","jta")),
    (419,13):("Bernice F Seligson",1,U,ARCHIVE,"The initialized filing has no exact field or independent link to a dated job.",
              "Find a signed earlier work statement; do not use similarly spelled Seligmann records.",()),
    (419,14):("Joseph P Seliquini",1,H,TEMPORAL,"The protected card and initialized name agree on March 1943 Army intake. NPS confirms later OSS service, but neither proves his first duty or a welding employer.",
              "Identify the civilian fabricator and find the initial reporting order; keep broad category separate from workplace.",("oss-europe",)),
    (419,15):("Lyle E Selix",1,P,ID,"A nonshared Army field matched, but the card reads Lyl E. Selix. The postwar Lyle E. printing does not establish that the omission was a wartime card error.",
              "Confirm signed given name and corroborate the Army card independently before publishing its chronology.",("selix-later",)),
    (419,16):("Anthony B Sella",1,U,ARCHIVE,"The exact field misses and no initialized literal or independent record supplies a dated job.",
              "Check the signed number and distinguish the middle initial before assigning a workplace.",()),
    (419,17):("Melvin J Sellers",1,U,ARCHIVE,"The exact field misses and namesakes lack supporting chronology for this initialized filing.",
              "Find two independent corroborating identifiers and a dated job or duty order.",()),
    (419,18):("Donald C Sellman",1,H,OCC,"The matching initialized card dates October 1941 Army intake. The broad residual construction category is not a particular trade or contractor.",
              "Locate a signing statement or dated union/employer record and the first posting.",()),
    (419,19):("Harry G Sells",1,H,TEMPORAL,"The matching protected card dates December 1942 intake and classifies a machinist apprenticeship without naming the employer.",
              "Seek a dated apprentice register and employer, then verify first Army or OSS orders.",()),
    (419,20):("Margaret A Sells",1,U,ARCHIVE,"The initialized but unnumbered filing is not a bridge to Harry's or any similarly named person's work.",
              "Find a dated signed civilian and wartime appointment record.",()),
    (419,21):("Conrad G Selvig",1,P,ID,"A Minnesota archival document places an identically initialized candidate on a university campaign list in 1939. The signed identity and name order are not established by this filing. It is not George's military record or a university job.",
              "Compare the jackets with the Minnesota family papers, including generation, signed name order and separate duty dates.",("selvig-mnhs","selvig-campaign")),
    (419,22):("George C Selvig",1,H,ARCHIVE,"The official Marine Corps history and indexed captain grade align for George Selvig. The later assignment establishes identity context, not earlier training or a civilian employer.",
              "Find the order before OSS and compare against Conrad's separate file without merging.",("selvig-usmc",)),
    (419,23):("Helen M Selvig",1,U,ARCHIVE,"The blank field supplies no identity bridge to a dated affiliation; adjacent surnames are not relationship evidence.",
              "Look for signed appointment, documented alternate name and earlier work statement.",()),
    (419,24):("William W Selvig",5,U,ID,"One initialized literal Army lead has no independent protected or wartime bridge to this unranked filing.",
              "Find a signed earlier posting and identity facts before attaching the literal lead.",()),
    (419,25):("Peter H Selz",5,H,VER,SELZ,"Find brewery payroll or a personnel application for precise hire and separation dates and the Signal Corps-to-OSS order.",("moma-early","moma-army","smithsonian","karlstrom")),
}
PRIOR={(418,41):OCC,(419,2):DONE,(419,7):CON}
GRADES={(418,39):"LT",(418,40):"T/5",(419,1):"Lt Col",(419,5):"CPL",(419,14):"T/4",(419,22):"CAPT"}
CARDS={
    (418,40):("200543","088",ENTRY),(418,42):("160442","316",ENTRY),(418,43):("100443","446",ENTRY),
    (418,46):("230741","002",ENTRY),(419,6):("160141","048",ENTRY),(419,7):("180742","902",RES),
    (419,8):("171145","405",ENTRY),(419,9):("120643","316",ENTRY),(419,11):("050743","097",ENTRY),
    (419,14):("090343","485",ENTRY),(419,15):("280644","992",ENTRY),(419,18):("231041","532",ENTRY),
    (419,19):("021242","794",ENTRY),
}
MISSES={(418,39),(418,44),(419,5),(419,16),(419,17),(419,25)}
PADDED={(418,39),(418,44)}
CONFLICTS={(419,7),(419,15)}
LITERAL={(418,n):1 for n in (39,40,42,43,44,46)} | {(419,n):1 for n in (3,5,6,8,11,12,14,18,19,24)}
CODES={
    (418,40):(171,"Ship captains, mates, pilots, and engineers"),
    (418,42):(172,"Farm hands, general farms"),(418,43):(173,"Lithographers"),(418,46):(170,"Actors and actresses"),
    (419,6):(171,"Draftsmen"),(419,9):(172,"Farm hands, general farms"),
    (419,11):(171,"Managers and officials, not elsewhere classified"),(419,14):(174,"Welders and flame cutters"),
    (419,18):(174,"Construction occupations, not elsewhere classified"),(419,19):(175,"Machinists' apprentices"),
}
MOMA="https://www.moma.org/momaorg/shared/pdfs/docs/learn/archives/transcript_selz.pdf"


def verify(db,archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
        coalesce(notes_raw,''),archive_location,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [r[:6] for r in raw]==[(pg,r,v[0],GRADES.get((pg,r),""),"","230/86/40/04") for (pg,r),v in ROWS.items()]
    members=db.execute("""SELECT COUNT(DISTINCT person_id) FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE box_number=?""",(BOX,)).fetchone()
    assert members==(len(ROWS),)
    ids,indexed=plan(db,418,419,True)
    selected={k:(v["page"],v["row"]) for k,v in indexed.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|MISSES
    assert all(indexed[k]["shared_identifier"]==(p==(419,7)) and
        indexed[k]["comparison_basis"]==("seven_digit_zero_padded_lead" if p in PADDED else "exact_eight_digit")
        for k,p in selected.items())
    seen={}
    for x in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        p=selected.get((x.source_record_id,x.person_id))
        if p:
            assert p not in seen and x.alignment==("name_conflict" if p in CONFLICTS else "name_agrees")
            if p in {(419,7),(419,9),(419,15)}:
                assert tuple(_tokens(x.army_name))=={(419,7):("SOLEE","HARVEY","T"),(419,9):("SELF","JOSEPH","M","JR"),
                    (419,15):("SELIX","LYL","E")}[p]
            seen[p]=(x.entry_date_code,x.occupation_code,x.card_layout)
    assert seen==CARDS
    counts={}
    for i in range(0,len(raw),12):
        probes={f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
            for p,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        hits=scan_name_leads_bounded(archive,probes)
        assert not any(h.saturated for h in hits.values())
        counts.update({tuple(map(int,k.split(":"))):len(h.leads) for k,h in hits.items() if h.leads})
    assert counts==LITERAL


def bibliography(page,prefix,prior):
    idx,army,tech,code=official()
    rows="39–46" if page==418 else "1–25"
    out=[dict(index_doc(idx,prefix,page,39 if page==418 else 1,BOX),
              locator=f"Printed p. {page}, rows {rows}; Box 695, location 230/86/40/04"),
         dict(army,key=prefix+"army",locator=f"Box 695, p. {page}; protected-field and name comparisons"),
         dict(tech,key=prefix+"tech",locator="PDF images 44–46; Army card format and coded civilian field")]
    for image in sorted({i for pos,(i,_) in CODES.items() if pos[0]==page}):
        labels=", ".join(dict.fromkeys(l for pos,(i,l) in CODES.items() if pos[0]==page and i==image))
        out.append(dict(code,key=prefix+f"code{image}",stable_url=code["stable_url"]+f"#page={image}",
                        locator=f"PDF image {image}; groups including {labels}"))
    existing = {
        418:{"bath":"bath-seiferheld-b857"},
        419:{"seitzer-obit":"wapo-seitzer-b858","oss-europe":"nps-seliquini-b858","selvig-usmc":"usmc-selvig-b858",
             "selvig-mnhs":"mnhs-selvig-b858","nypl":"nypl-seligmann-b858"}
    }
    for key,original in existing[page].items():
        out.append(dict(prior[original],key=prefix+key))
    entries = {
        418:[
            ("seafarer","https://krigsseilerregisteret.no/en/sjofolk/533840","Alf Hansen Seierstad: wartime seafarer record",
             None,"Krigsseilerregisteret / Arkivet Peace and Human Rights Centre",None,
             "Engagements (4), and Army service note; Norwegian archival series RA/S-3545/G/Gg",B),
            ("new-zealand","https://krigsseilerregisteret.no/en/skip/20293","M/T New Zealand: wartime vessel history",
             "H. Larsson-Fedde (vessel chronology)","Krigsseilerregisteret / Arkivet Peace and Human Rights Centre",None,
             "Fleet affiliation and dated ownership history; Nortraship service 1940–45",B),
            ("broadcasting","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1941/1941-11-17-BC.pdf#page=22",
             "Broadcasting, November 17, 1941: Short Wave Research, Inc. formation notice",None,
             "Broadcasting / World Radio History","1941-11-17","PDF image 22; formation notice and treasurer's name",C),
        ],
        419:[
            ("moma-early",MOMA+"#page=2","Interview with Peter Selz, MoMA Oral History Program",
             "Peter Selz; interviewer Sharon Zane","Museum of Modern Art Archives","1994-02-14",
             "Tape 1, side 1, transcript pp. 2–5; Fieldston, Columbia, and the Rheingold brewery in Brooklyn",B),
            ("moma-army",MOMA+"#page=5","Interview with Peter Selz, MoMA Oral History Program",
             "Peter Selz; interviewer Sharon Zane","Museum of Modern Art Archives","1994-02-14",
             "Tape 1, side 1, transcript p. 5; paid brewery work followed by Army Signal Corps and OSS",B),
            ("smithsonian","https://www.aaa.si.edu/collections/interviews/oral-history-interview-peter-howard-selz-11943",
             "Oral history interview with Peter Howard Selz, 1999 November 3","Peter Howard Selz and Paul J. Karlstrom",
             "Smithsonian Institution, Archives of American Art","1999-11-03",
             "Collection item 11943; authoritative full form of his name and early New York context",B),
            ("karlstrom","https://www.ucpress.edu/books/peter-selz/hardcover","Peter Selz: Sketches of a Life in Art",
             "Paul J. Karlstrom, with Ann Karlstrom","University of California Press","2012",
             "Chapter 2, printed pp. 20–24; paid brewery duties, New York schooling and pre-OSS Signal Corps service",C),
            ("uchicago","https://artshumanities.uchicago.edu/news/life-embraces-art","Life Embraces Art",None,
             "University of Chicago Arts & Humanities","2012","Prewar Columbia attendance and paid brewery work; Chicago was later",B),
            ("copyright","https://archive.org/details/catalogofcopyrig374libr/page/n100/mode/2up",
             "Catalog of Copyright Entries, 1942, Part 4, vol. 37, no. 3","U.S. Copyright Office",
             "Library of Congress","1942","Commercial Prints entry 4214, KK 12524; Liebmann Breweries, Inc. and Rheingold in Brooklyn",A),
            ("seitz-training","https://www.nps.gov/articles/transforming-prince-william-forest-park-into-military-camps.htm",
             "Transforming Prince William Forest Park into Military Camps","John Whiteclay Chambers II","National Park Service",None,
             "Chapter on wartime OSS camps, notes 83–85; identifies Major Albert B. Seitz in the OSS role by late 1942",A),
            ("selvig-campaign","https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01305/pdfa/01305-00024.pdf#page=4",
             "Minnesota Union Building Campaign letterhead","Greater University Corporation","Minnesota Historical Society","1939",
             "PDF image 4; membership list includes Conrad G. Selvig but supplies neither middle name nor wartime identity",B),
            ("selix-later","https://sdxl.fi/wp-content/uploads/2017/09/1968-4.pdf#page=25",
             "Radio listener magazine, 1968, no. 4: notice naming Lyle E. Selix",None,"Suomen DX-Liitto","1968",
             "PDF image 25; later spelling only; no bridge to the protected 1944 fields",C),
            ("jta","https://iiif.library.cmu.edu/file/OUT_1945_022_012_08241945/OUT_1945_022_012_08241945.pdf#page=2",
             "Capital Spotlight","Herbert Seligmann","American Jewish Outlook / Carnegie Mellon University Libraries",
             "1945-08-24","Printed p. 2; byline identifies JTA bureau role, not OSS appointment",C),
        ],
    }
    return out+[source(prefix+k,url,title,author,repo,date,where,quality)
               for k,url,title,author,repo,date,where,quality in entries[page]]


def organizations(db,page,p):
    existing={
        418:{"army":ARMY_ID,"shortwave":"56cd256b-2c09-5430-b92e-200416310904",
             "nortraship":"30aa5e06-f0eb-5931-ae47-e98c8bf5fcf7"},
        419:{"army":ARMY_ID,"signal":"37fe0e48-9745-5a0a-8e04-6be9bc7c5c91",
             "columbia":"87e3d52a-9ace-512a-9677-e966b7fbd5e5"},
    }
    orgs=[existing_org(db,p+k,aid) for k,aid in existing[page].items()]
    if page==419:
        orgs.extend([
            dict(key=p+"liebmann",canonical_name="Liebmann Breweries, Inc.",historical_name="Liebmann Breweries, Inc.",
                aliases=["Rheingold Brewery","Liebmann Brewery"],organization_type="brewery",sector="business_and_industry",
                city="Brooklyn",state_or_region="New York",country="United States",
                normalization_notes="The 1942 Copyright Office catalogue ties Rheingold to Liebmann Breweries, Inc. Historical Brooklyn employer; not a modern brand owner."),
            dict(key=p+"fieldston",canonical_name="Fieldston School",historical_name="Fieldston School",
                organization_type="secondary school",sector="academia_and_research",
                city="New York City",state_or_region="New York",country="United States",
                normalization_notes="The interview calls this high school Fieldston. Attended as a student; not a school appointment."),
        ])
    return orgs


def roles(pos):
    if pos==(419,25):
        return [
            result("signal","Regular Army, Signal Corps","Signal Corps soldier","military_assignment","high",B,
                   "Served in regular Army before volunteering for OSS; effective date not established",IMMEDIATE,
                   "Selz recalled that he served in the regular Army Signal Corps and volunteered when offered an OSS assignment.",
                   "First-person account gives the sequence. It does not give the reporting date or a narrower last duty unit.",
                   ("moma-army","karlstrom"),("smithsonian",),immediate=True),
            result("liebmann","Rheingold Brewery","Brewery worker","employment","high",B,
                   "Approximately three years according to Selz; before Army service; no exact hire or departure date",BOUNDED,
                   "Selz describes paid work at the Rheingold Brewery in Brooklyn after college and before entering the Army.",
                   "The oral history and biography agree on the sequence. The Copyright Office catalogue establishes the historical maker's name, not the payroll dates.",
                   ("moma-early","moma-army","karlstrom"),("copyright","uchicago"),last=True,field="named",
                   location=("Brooklyn","New York","United States")),
            result("columbia","Columbia","University student","student","high",B,
                   "One year before the brewery job; exact registration dates not established",EARLY,
                   "Selz recalls attending Columbia for one year, then taking the brewery job.",
                   "This is student attendance, not a degree or a university employer.",("moma-early","uchicago"),
                   location=("New York City","New York","United States")),
            result("fieldston","Fieldston","High-school student","student","high",B,
                   "One year following arrival from Germany and before Columbia",EARLY,
                   "Selz identifies Fieldston as his American high school before Columbia.",
                   "Named schooling only; no employment or exact enrollment date is inferred.",("moma-early",),
                   location=("New York City","New York","United States")),
        ]
    if pos==(418,41):
        return [
            result("shortwave","Short Wave Research, Inc.","Treasurer","professional_affiliation","high",C,
                   "Dated November 1941 formation notice",EARLY,
                   "The contemporary broadcasting trade journal identifies David F. Seiferheld as treasurer of the newly formed nonprofit Short Wave Research, Inc.",
                   "This is an earlier documented office. It does not establish salary, a civil-service appointment or a last civilian employer.",
                   ("broadcasting",),("bath",),location=("New York City","New York","United States")),
        ]
    if pos not in CODES:
        return []
    raw,_,_=CARDS[pos]
    day=historical_entry_date(raw)
    image,label=CODES[pos]
    basis=EARLY if day<"1942-06-13" else OPEN
    ctx={ (418,40):("seafarer",), (419,14):("oss-europe",) }.get(pos,())
    precision="Matching card dates this Army intake event only"
    why="The Army intake record is not the first posting or a transfer date."
    if pos==(418,40):
        why="The seafarer register separately begins its recorded Army service on 27 May 1943. Both dates are retained; neither is an OSS reporting date."
    out=[
        result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
               precision,basis,f"The matching Army record dates the intake event to {day}.",why,("army","tech"),ctx,start=day),
        result(None,None,label,"unknown","medium",A,"Civilian category recorded at Army intake",basis,
               f"The Army card records the civilian group {label}.",
               "This field does not name an employer, select a particular job within the group or prove the last civilian job.",
               ("army",f"code{image}")),
    ]
    if pos==(418,40):
        out.extend([
            result("nortraship","M/T New Zealand in Nortraship service","Assistant in the engine department (maskinassistent)",
                   "employment","high",B,"Signed on 1 July 1942; signed off 30 April 1943 at San Francisco",BOUNDED,
                   "The seafarer register dates Seierstad's final listed civilian engagement as a shipboard engine assistant on M/T New Zealand.",
                   "The vessel history establishes Nortraship operation, not the signer of his employment contract. This is the last documented civilian engagement before Army intake, not the immediate OSS affiliation.",
                   ("seafarer","new-zealand"),("army",),start="1942-07-01",end="1943-04-30",last=True,field="unnamed"),
            result("nortraship","M/T New Zealand in Nortraship service","Motorman","professional_affiliation","high",B,
                   "Signed on 28 April 1941; engagement ended 30 June 1942 before change of role",EARLY,
                   "The engagement register lists him as a motorman aboard M/T New Zealand before the assistant appointment.",
                   "This was an earlier shipboard role. Neither vessel ownership nor wartime operation alone identifies a payroll employer.",
                   ("seafarer","new-zealand"),start="1941-04-28",end="1942-06-30"),
            result(None,"M/T Thorshov","Motorman","professional_affiliation","high",B,
                   "Two distinct engagements: 23 March 1938 to 27 June 1940 and 16 August 1940 to 20 February 1941",EARLY,
                   "The seafarer's record lists two engagements as motorman on the merchant ship M/T Thorshov.",
                   "The interval between engagements is not treated as continuous work; neither a legal employer nor wartime military rank is inferred.",
                   ("seafarer",)),
        ])
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    verify(db,archive)
    previous={}
    for slug in ("418-seerley-seitelman-review_batch-857","419-seitz-selvig-review_batch-858"):
        raw=json.loads((ROOT/f"research/evidence-page{slug}_2026-10-16.json").read_text(encoding="utf-8"))
        previous.update({s["key"]:s for s in raw["sources"]})
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=PREFIX+"v1",reviewer="Before OSS: Box 695 documentary review",**{f:[] for f in fields})
    for page in (418,419):
        p=PREFIX+f"p{page}-"
        variants={(418,40):["Alf Hansen Seierstad"],(419,25):["Peter Howard Selz","Peter Selz"]}
        cases={r:(n,BOX,PRIOR.get((pg,r),ARCHIVE),prior,i,status,variants.get((pg,r)),evidence,
                  f"Box {BOX}: {follow}",tuple(dict.fromkeys((*refs,"army"))),
                  roles((pg,r)))
               for (pg,r),(n,prior,i,status,evidence,follow,refs) in ROWS.items() if pg==page}
        part=assemble(db,started,completed,bibliography(page,p,previous),organizations(db,page,p),cases,
                      prefix=p,reviewer=out["reviewer"],page=page,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            n,_,i,_,evidence,*_=ROWS[(page,r)]
            a.update(query_variant_type="box695_documentary_review",
                query_text=f"{n}: printed filing, bounded Army spelling and protected fields where applicable, and occupation and institution checks.",
                rejection_reasons=evidence,candidate_sources_rejected=int(i in {U,P,X} or (page,r)==(419,8)))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        for key in fields:
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
