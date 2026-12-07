"""Review all Box 780 filings, including the out-of-sequence Tordter row."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 780, "230/86/42/02", "2026-12-07", "b1516-box780-"
OUT = ROOT / f"research/evidence-box780-closeout_batch-1516_{DATE}.json"
OLD = (
    "evidence-page469-gordon-r-tobin-to-page470-n-s-tokutaro-review_batch-958_2026-10-29.json",
    "evidence-page470-w-c-toland-to-peter-tomkins-review_batch-959_2026-10-29.json",
    "evidence-area-c-and-special-operations-pathways_batch-033_2026-07-29.json",
)
F, FULL, TEMP, V, Q = "confirmed", "completed", "needs_temporal_review", "verified_employer_found", "probable"
PIN = {
    (469,29):("name_conflict","1942-10-29","583",RES),
    (469,33):("name_conflict","1943-05-22","101",ENTRY),
    (469,41):("name_agrees","1942-12-09","992",RES),
    (470,3):("name_agrees","1941-12-08","426",ENTRY),
    (470,4):("name_agrees","1943-04-09","006",ENTRY),
    (470,7):("name_agrees","1942-12-08","992",RES),
}
HITS = {r:1 for r in ((469,28),(469,33),(469,35),(469,40),(469,41),(469,44),(470,3),(470,4),(470,6),(470,7))}
TOBY=("The exact protected field selects a reserve card spelling the given name Gerald, rather than Gerard. "
      "The surname and middle initial agree, but there is no independent document tying the two given names. "
      "The card's occupational category is a qualified lead only; the reserve date is not activation.")
ARTHUR=("The protected field selects a May 1943 card with an interrupted given-name field. A separate literal "
        "Arthur F Todd lead dates to January 1944 and has a different field and category. Neither is a reason to merge "
        "the cards; the May candidate's bookkeeping category remains qualified pending signed identification.")
TODA=("The December 22, 1944 University of Maryland program names Honey Mitsuye Toda as a B.A. candidate. "
      "The January 27, 1945 Manzanar Free Press reports her sociology degree and Maryland secretary job and separately "
      "recalls her school-office work while incarcerated at Manzanar. The degree and employment are distinct. "
      "No dated OSS appointment in the inspected material establishes which role preceded it.")
TODD=("Only row 41 affirmatively links to the December 9, 1942 reserve accession. The House biography documents "
      "a Cornell B.S. in 1942 and wartime Signal Corps and OSS service. It does not date activation, the Signal Corps "
      "posting, or an OSS transfer. The June literal card does not establish a link to the separately indexed row 40.")
YUGO=("The Yugoslav military document records liaison duties. A May 1944 report and the State Department's 1944 "
      "correspondence name the Washington assistant military attaché; a later archival letter independently supplies "
      "the J initial. These sources do not establish a U.S. commission, OSS employment contract or transfer date.")
TOFTE=("Kraks Blå Bog and the Washington Post both name the East Asiatic Company. The Danish directory separately "
       "records a Copenhagen fruit-auction secretaryship in 1938–41, while the obituary places him in the Far East "
       "when Denmark was occupied. The Copenhagen role is a qualified last-civilian candidate, not an established "
       "continuous location or term. The CIA historical review confirms British service before the U.S. Army and "
       "a transfer to OSS by February 18, 1943. The unlinked February literal card does not date first Army accession.")
SLOCUM=("Densho names Tokutaro Nishimura Slocum and documents university study, World War I Army service, "
        "later community activity and OSS work. The contemporary WRA photograph confirms his name and JACL context. "
        "Neither community participation nor forced incarceration is a payroll job or a proven immediate OSS predecessor.")
RALPH=("Two biographies date Columbia graduation to 1938 and the New Leader editorship to 1940. The April 1943 "
       "Army card and biography support intervening Army service. The biography identifies his initial assignment "
       "and OSS-sponsored Cornell training but does not establish that the first posting directly preceded OSS. "
       "The sponsored training is not Cornell employment.")

ROWS = {
    (469,28):("Floyd C Tobrocke",H,FULL,H,FULL,"The obituary documents 1940 Illinois graduation and wartime Army service. The April 1941 literal card lacks a direct field link; later school employment cannot be backdated.","Seek a signed work record and Army transfer order."),
    (469,29):("Gerard A Toby",H,OCC,Q,ID,TOBY,"Check the signed given name, any formal alias and military activation."),
    (469,30):("John Tocarsic",U,ARCHIVE,U,ARCHIVE,"No linked earlier workplace or dated posting under the printed name.","Compare original signature and multilingual spelling variants."),
    (469,31):("Francis Tocci",U,ARCHIVE,U,ARCHIVE,"No independently linked role; same-name records do not fix the identity.","Seek middle name, prior employment and original signature."),
    (469,32):("Honey M Toda",H,FULL,H,TEMP,TODA,"Request the original OSS appointment and payroll chronology for the school roles."),
    (469,33):("Arthur F Todd",H,OCC,Q,ID,ARTHUR,"Check the original Army card image and a signed OSS posting before accepting either card."),
    (469,34):("Frederick P Todd",U,ARCHIVE,U,ID,"Later Military Academy museum records name Frederick P Todd, but no independent bridge connects that career to this OSS filing.","Seek the signed personnel form and prewar Military Academy or Army records."),
    (469,35):("Harvey A Todd",U,ARCHIVE,U,ID,"The padded comparison missed and the literal candidate cannot replace it.","Compare the original field and require independent corroboration."),
    (469,36):("Howard F Todd",U,ARCHIVE,U,ARCHIVE,"No linked prior employment under the initialized name.","Seek two identifiers beyond the printed name."),
    (469,37):("Letha M Todd",U,ARCHIVE,U,ARCHIVE,"No independently linked wartime person or prior role.","Seek a signed name, earlier employer and recruiting date."),
    (469,38):("Luella A Todd",U,ARCHIVE,U,ARCHIVE,"No reliably linked earlier job or assignment.","Find the signed name and contemporary location."),
    (469,39):("Millard H Todd",U,ARCHIVE,U,ID,"No exact Army hit in the eligible comparison; the missing hit is not evidence of civilian status.","Verify the field type and signed initials."),
    (469,40):("Paul H Todd",U,ARCHIVE,U,ID,"The June 1942 literal card does not establish a link to this filing. Row 41's reserve evidence cannot be shared.","Compare both indexed folders and their original signed fields."),
    (469,41):("Paul H Todd",F,FULL,F,FULL,TODD,"Check the Cornell commencement and Signal Corps and OSS effective orders."),
    (469,42):("Suzanne Todd",U,ARCHIVE,U,ARCHIVE,"Unrelated modern namesakes do not identify the wartime filing.","Find a full wartime name and independently corroborated prior role."),
    (469,43):("Borislav J Todorovic",H,FULL,H,TEMP,YUGO,"Find assignment orders that identify whether the OSS file records employment, liaison or referral."),
    (469,44):("Hans V Tofte",H,FULL,H,V,TOFTE,"Compare Danish company records and official enlistment and transfer orders."),
    (469,45):("Stewart T Togans",U,ARCHIVE,U,ID,"Handley's 1942 scrapbook index names Stewart Thomas Togans. The uninspected clipping is a targeted lead, not a resolved identity or employer.","Request Gertrude Over Bageant scrapbook 1 p. 107, May 6, 1942, and check against the signed OSS filing."),
    (469,46):("Frances J Togliavia",U,ARCHIVE,U,ARCHIVE,"No dated employer independently connected to this name.","Check variants against the signed original, then seek work or appointment history."),
    (470,1):("N S Tokutaro",H,FULL,H,FULL,SLOCUM,"Seek the original OSS appointment and each institution's exact attendance dates."),
    (470,2):("W C Toland",U,ARCHIVE,U,ARCHIVE,"Initials alone do not distinguish the available same-surname leads.","Seek a signed full name, branch and earlier work."),
    (470,3):("Milo Tole",H,OCC,H,OCC,None,"Find the named tailoring shop or individual work record and the first military posting."),
    (470,4):("Ralph R Toledano",F,V,F,V,RALPH,"Verify the antiaircraft and later training orders; do not treat Cornell as pre-OSS civilian work."),
    (470,5):("Albert C Tolie",U,ARCHIVE,U,ID,"The protected-field comparison did not return an exact card; the similar spelling Tole is separately indexed.","Check signature, branch and field type."),
    (470,6):("Joseph E Toliver",U,ARCHIVE,U,ID,"A literal Army lead is not independently linked; Tolliver is a search variant only.","Find two corroborating identifiers and the original placement."),
    (470,7):("John H Tolleson",H,FULL,H,FULL,None,"Find the unnamed school and the effective activation and OSS transfer records."),
    (470,40):("Dwight M Tordter",U,ARCHIVE,U,ARCHIVE,"The source prints Box 780 and “? Move t” outside the surrounding run. Neither the move note nor variants establish another file or prior occupation.","Inspect this printed filing and obtain the full move annotation; do not shift it to Box 781."),
}
CATEGORIES = {
    (469,29):("gerard-toby-army-category-b958","occupation-gerard-toby-army-b958","Repairmen and mechanics, not elsewhere classified","unknown"),
    (469,33):("arthur-todd-army-category-b958","occupation-arthur-todd-army-b958","Bookkeepers and cashiers, except bank cashiers","unknown"),
    (470,3):("army-occupation-milo-tole-b959","occupation-milo-tole-army-b959","Tailors and tailoresses","unknown"),
    (470,4):("army-occupation-ralph-r-toledano-b959","occupation-ralph-r-toledano-army-b959","Authors, editors and reporters","unknown"),
    (470,7):("army-occupation-john-h-tolleson-b959","occupation-john-h-tolleson-army-b959","Student; school not identified on the Army card","student"),
}


def army_note(pos):
    _,date,_,layout = PIN[pos]
    event = "reserve accession, not activation" if layout==RES else "Army accession"
    return (f"The Army card dates {event} to {date} and records {CATEGORIES[pos][2]}. "
            "It names no employer or exact civilian work dates and does not date OSS entry.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx,army,tech,codes = official()
    originals = {"floyd":"indystar-floyd-tobrocke-b958","toda-letter":"scu-honey-toda-letter-b958",
                 "house":"house-paul-todd-b958","frus":"frus-borislav-todorovich-b958",
                 "yugo":"znaci-borislav-todorovic-b958","slocum":"densho-tokutaro-slocum-b958",
                 "ralph-wp":"washpost-ralph-toledano-b959"}
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=469",archival_identifier="RG 226, Entry A1-224, Box 780",
             locator="Printed p. 469 rows 28–46."),
        dict(idx,key=P+"index470",stable_url=idx["stable_url"]+"#page=470",archival_identifier="RG 226, Entry A1-224, Box 780",
             locator="Printed p. 470 rows 1–7 and 40; Tordter retains the printed move note."),
        dict(army,key=P+"army",locator="Exact, padded and bounded literal comparisons; protected fields withheld."),
        dict(tech,key=P+"tech",locator="Physical pp. 44–46; accession dates, reserve layout and name fields."),
        dict(codes,key=P+"codes",locator="Historical Army civilian occupational categories, not employer names."),
        *(dict(prior_item(old,"sources",key),key=P+n) for n,key in originals.items()),
        source(P+"toda-umd","https://archive.hshsl.umaryland.edu/bitstream/10713/3875/1/1938-1948.pdf#page=145",
               "University of Maryland commencement program, December 22, 1944","University of Maryland","UMB Digital Archive","1944-12-22",
               "Program headed Friday, December 22, 1944; B.A. candidates list Honey Mitsuye Toda.",A),
        source(P+"toda-press","https://downloads.densho.org/ddr-densho-125/ddr-densho-125-307-mezzanine-0d7a873249.pdf#page=2",
               "Former Resident Receive High Honors",None,"Manzanar Free Press / Densho","1945-01-27",
               "Printed p. 2; degree, current university secretary work and earlier Manzanar education office.",C),
        source(P+"toda-church","https://tile.loc.gov/storage-services/service/sgp/sgpbatches/batch_dlc_anacostia_ver01/data/sn84025948/0023728866A/1942112101/0403.pdf#page=1",
               "Fellowship Program",None,"Manzanar Free Press / Library of Congress","1942-11-21",
               "Printed p. 3; volunteer co-chair for a Young People's Fellowship meeting, not school employment.",C),
        source(P+"toda-photo","https://cdm16855.contentdm.oclc.org/digital/collection/p16855coll4/id/298",
               "Manzanar Collection photograph, September 1942",None,"CSU Japanese American Digitization Project","1942-09",
               "Item slo_maco_0025; presence in Manzanar, not evidence of employment.",B),
        source(P+"time","https://time.com/archive/6897813/yugoslavia-for-king-country/",
               "Yugoslavia: For King & Country",None,"Time","1944-05-01",
               "Opening paragraphs; former staff service and current assistant military attaché.",C),
        source(P+"yugo-letter","https://nara-media.s3.amazonaws.com/dc-metro/rg-498/5701212/5701212_Box626_Folder6/5701212_Box626_Folder6.pdf#page=10",
               "Letter of September 20, 1945 in RG 498, Box 626, Folder 6",None,"National Archives","1945-09-20",
               "PDF image 10 names Major Borislav J. Todorovich; consulted only for identity corroboration.",A),
        source(P+"krak","https://www.rosekamp.dk/Kraks_BB_1957/T.htm",
               "Kraks Blå Bog, 1957: Hans V. Tofte",None,"Krak","1957",
               "TOFTE Hans V entry; 1929 East Asiatic affiliation, 1931 branch service, 1938–41 fruit auction, British then U.S. service.",C),
        source(P+"tofte-obit","https://www.washingtonpost.com/archive/local/1987/08/30/hans-v-tofte-76-dies/c59419dc-5700-4396-9e4e-dd6de294d511/",
               "Hans V. Tofte, 76, Dies","Richard Pearson","The Washington Post","1987-08-30",
               "Early life paragraph names the East Asiatic Company and reports his Far East location when Denmark was occupied.",C),
        source(P+"cia-review","https://www.cia.gov/resources/csi/static/88f549812ca924036653ab78dfe6e9c2/Studies-in-Intelligence-Unclassified-Extracts-69-4-Dec2025.pdf#page=67",
               "Intelligence Officer's Bookshelf: Review of David Foy's Superspy",None,"Studies in Intelligence / CIA","2025-12",
               "PDF image 67; Danish Navy, British Army, United States Army, and by-February-18, 1943 OSS transfer.",C),
        source(P+"company-archive","https://arkiv.dk/vis/5820900","Det Østasiatiske Kompagni A/S",None,"Svendborg Byhistoriske Arkiv",
               None,"A7531; Danish legal name and English alias EAC, contextual normalization only.",B),
        source(P+"fruit-company","https://biografiskleksikon.lex.dk/Artom_Rand","Artom Rand",None,"Dansk Biografisk Leksikon",
               None,"Distinguishes Københavns Frugtauktioner from Københavns Grønttorvs Auktion; context only, not a Tofte employment record.",B),
        source(P+"slocum-ww1","https://csus.contentdm.oclc.org/digital/collection/jaac/id/387/","Tokutaro Slocum",None,
               "Sacramento State University Library",None,"Japanese American Archival Collection MSS-94/01, JC17:523; WWI service and JACL context.",B),
        source(P+"slocum-photo","https://encyclopedia.densho.org/sources/en-denshopd-i226-00022-1/",
               "Tokutaro Slocum in front of the Japanese American Citizens League headquarters",None,"War Relocation Authority / Densho","1942-04-11",
               "WRA B-56; photo description places him at the JACL's Los Angeles headquarters.",A),
        source(P+"ralph-lat","https://www.latimes.com/archives/la-xpm-2007-feb-10-me-toledano10-story.html",
               "Ralph de Toledano, 90; prolific author and ‘nonconformist conservative’",None,"Los Angeles Times","2007-02-10",
               "Early biography; Columbia degree, New Leader editorship, initial Army role and subsequent language training.",C),
        source(P+"togans","https://www.handleyregional.org/sites/default/files/2019-05/281%20THL%20Index%20to%20Scrapbook%201.pdf#page=329",
               "Index to World War II Scrapbooks, 1942",None,"Stewart Bell Jr. Archives / Handley Regional Library",
               None,"281 THL, scrapbook 1 p. 107, May 6, 1942, Stewart Thomas Togans; clipping not yet inspected.",B),
        source(P+"fred-todd","https://museum.dmna.ny.gov/application/files/3016/1607/4069/2003.0001-Kingston.pdf#page=20",
               "Kingston Archives",None,"New York State Military Museum",None,
               "PDF image 20; museum directorship in later correspondence, not a pre-OSS career or secure identity bridge.",B),
        source(P+"tolleson","https://www.ossreborn.com/files/OSS_Sum10_Final.pdf#page=9",
               "OSS Society Journal, summer 2010",None,"OSS Society","2010",
               "PDF image 9; memorial inscription corroborates the name and service, not initial duty or education.",B),
    ]
    ids = {
        "army":"28a26f92-78af-5a1a-9c09-a843eb5975b4", "ralph-army":"24cec6d5-c3cc-5dc4-b8c9-10ef805535e9",
        "eac":"19cb4189-ef67-5d85-85b5-5b19065c045a","soe":"b917eced-da73-5c67-8579-3fdacb16a31a",
        "navy":"c470f0ac-b6c0-5b76-b934-c953101b5537","cornell":"e1357e85-f9f9-5409-b56d-a75b4c3326fa",
        "umd":"57b220a8-e7c0-53d8-8565-a287d3bc6bd7","manzanar-school":"8e6ac20e-c3f4-5672-89ff-252ef43984f7",
        "embassy":"7785d273-e5f6-5c30-98c4-50faa633bfe6","royal-yugo":"e26dbadb-4a0b-5b59-ba26-722c20551bba",
        "signal":"37fe0e48-9745-5a0a-8e04-6be9bc7c5c91","new-leader":"6aeece32-5aa0-53b0-ac35-f3250ac779a1",
        "columbia":"00c59a69-e069-5d73-bb96-9a18bd7ceaee","minnesota":"a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1",
    }
    orgs = [existing_org(db,P+k,id_) for k,id_ in ids.items()]
    orgs.extend([
        dict(key=P+"fruit",canonical_name="Københavns Frugtauktioner",historical_name="Københavns Frugtauktioner",
             organization_type="fruit auction business",sector="business_and_industry",city="Copenhagen",country="Denmark",
             normalization_notes="Historical name from Kraks Blå Bog; do not merge with Københavns Grønttorvs Auktion."),
        dict(key=P+"fellowship",canonical_name="Young People's Fellowship, Manzanar Christian Church",
             historical_name="Young People's Fellowship of the Manzanar Christian church",organization_type="church fellowship",
             sector="labor_nonprofit_and_religion",country="United States",
             normalization_notes="Program-level volunteer affiliation; not a paid church staff role."),
    ])

    refs = {
        (469,28):("floyd",),(469,32):("toda-umd","toda-press","toda-letter","toda-photo","toda-church"),
        (469,34):("fred-todd",),(469,41):("house",),(469,43):("frus","yugo","time","yugo-letter"),
        (469,44):("krak","tofte-obit","cia-review","fruit-company","company-archive"),
        (469,45):("togans",),(470,1):("slocum","slocum-ww1","slocum-photo"),
        (470,4):("ralph-wp","ralph-lat"),(470,7):("tolleson",),
    }
    extra = {
        (469,32):[result("fellowship","Young People's Fellowship of the Manzanar Christian church","Meeting co-chair",
            "volunteer","medium",C,"Announced November 21, 1942; one program, not a continuous appointment",OPEN,
            "The November 21 Manzanar Free Press names Honey Toda as co-chair for the fellowship meeting.",
            "This is a dated community activity, not proof of paid work or an immediate OSS predecessor.",("toda-church",),("toda-letter","toda-photo"),
            location=("Manzanar","California","United States"))],
        (469,44):[
            result("eac","Det Østasiatiske Kompagni, A/S / East Asiatic Co.","Employee; Manchurian branch assignment documented",
                "employment","high",C,"Hired in 1929 per Krak, branch duty in 1931; actual end date unknown",EARLY,
                "Krak and the Washington Post name the Danish East Asiatic Company as Hans Tofte's early employer.",
                "The Danish directory records a Manchurian branch in 1931. The employer is verified; the departure date is not.",
                ("krak","tofte-obit"),("company-archive",),start="1929",field="named"),
            result("fruit","Kbhvns Frugtauktioner","Secretary","employment","medium",C,
                "1938–41 per the Danish directory; competing account of his 1940 location", "probable_immediate",
                "Kraks Blå Bog reports a Copenhagen fruit-auction secretaryship in 1938–41.",
                "This is the latest named civilian appointment in the Danish directory. The obituary places him in East Asia in 1940, so do not treat the span or last-employer status as settled.",
                ("krak",),("tofte-obit","fruit-company"),start="1938",end="1941",location=("Copenhagen",None,"Denmark"),
                last=True,field="named"),
            result("navy","Danish Navy","Naval service","military_assignment","medium",C,"From 1930 according to the reviewed chronology; end unknown",EARLY,
                "The CIA historical review places Hans Vilhelm Tofte in the Danish Navy after university study.",
                "This is earlier naval service; do not infer duration or continuity from the company chronology.",("cia-review",),start="1930"),
        ],
        (470,1):[
            result("army","U.S. Army, 82nd Division, 328th Infantry","World War I Army service","military_assignment","high",B,
                "World War I; accession and discharge dates not supplied",EARLY,
                "Densho records World War I service with the U.S. Army's 328th Infantry, 82nd Division.",
                "The Sacramento State archival description confirms the earlier veteran status. This was not the immediate OSS assignment.",
                ("slocum","slocum-ww1")),
            result("minnesota","University of Minnesota","University graduate","student","medium",B,
                "Before Columbia law school and World War I service; graduation year not supplied",EARLY,
                "Densho reports that Tokutaro Nishimura Slocum graduated from the University of Minnesota.",
                "Graduation does not identify paid university work.",("slocum",)),
            result("columbia","Columbia University","Law student; left to enter Army","student","medium",B,
                "Before World War I Army service; no graduation claimed",EARLY,
                "Densho reports he left Columbia law studies to enlist for World War I.",
                "An earlier student affiliation, not a legal employer or a completed law degree.",("slocum",)),
        ],
        (470,4):[result("columbia","Columbia University","Undergraduate in literature and philosophy","student","high",C,
            "Degree in 1938; class publication not a payroll role",EARLY,
            "Both biographies place Ralph de Toledano at Columbia University, where he earned an undergraduate degree in 1938.",
            "Student status precedes The New Leader appointment and is not employment.",("ralph-wp","ralph-lat"),end="1938",
            location=("New York","New York","United States"))],
    }
    batch = None
    for page in (469,470):
        cases = {}
        for pos,(name,before,prior,identity,status,note,follow) in ROWS.items():
            if pos[0]!=page:
                continue
            records=list(extra.get(pos,[]))
            if pos in {(469,41),(470,3),(470,7)}:
                _,date,_,layout=PIN[pos]
                title="Army reserve accession; activation unknown" if layout==RES else "Army accession; first posting unknown"
                records.append(result("army","U.S. Army",title,"military_assignment","medium",A,
                    "Card dates accession only; first posting and OSS transfer not established",OPEN,
                    f"The concordant Army card records {title.split(';')[0].lower()} on {date}.",
                    "Accession is separate from active duty and specific duties.",("army","tech"),start=date))
            variants = {
                (469,29):[],(469,33):[],
                (469,32):["Honey Mitsuye Toda"],(469,41):["Paul Harold Todd Jr."],
                (469,43):["Borislav Todorovich","Borislav Todorović","Bora Todorovic"],
                (469,44):["Hans Vilhelm Tofte"],(470,1):["Tokutaro Nishimura Slocum","Tokie Slocum"],
                (470,4):["Ralph de Toledano"],
            }.get(pos)
            cases[pos[1]]=(name,BOX,prior,1,identity,status,variants,note or army_note(pos),
                           f"Box 780: {follow}",("army","tech")+refs.get(pos,())+(("index470",) if page==470 else ()),records)
        part=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 780 work, education, accession and out-of-sequence filing review")
        if batch is None:
            batch=part
        else:
            for key in ("affiliations","claims","person_updates","research_attempts"):
                batch[key].extend(part[key])

    def amend(table,key,**kw):
        batch[table].append(dict(prior_item(old,table,key),**kw))

    def recite(key,statement,timing,support,context=(),**kw):
        amend("claims",key,claim_text=statement,evidence_excerpt=None,evidence_paraphrase=statement,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k,support_type="context_only") for k in context],**kw)

    for pos,(aff,claim,label,kind) in CATEGORIES.items():
        uncertain = pos in {(469,29),(469,33)}
        note = ROWS[pos][5] if uncertain else army_note(pos)
        amend("affiliations",aff,relationship_type=kind,role_title=label,start_date=None,end_date=None,
              employer_name_status=None,pre_oss_temporal_basis=OPEN,date_precision="Civilian category; work dates unknown.",
              research_notes=note,**({"identity_confidence":Q} if uncertain else {}))
        recite(claim,note,"A category on the card does not establish the start, end, or employer of civilian work.",("army","codes"),("tech",))
    for k,note in (("identity-gerard-toby-army-b958",TOBY),("identity-arthur-todd-army-b958",ARTHUR)):
        recite(k,note,"The candidate card dates accession only; identity requires corroboration.",("index","army"),("tech",),
               claim_confidence="medium",publication_status="publish_qualified")

    amend("affiliations","honey-toda-umd-student-b958",organization_key=P+"umd",end_date="1944-12-22",
          role_title="Bachelor of Arts candidate; sociology student",date_precision="Commencement roster dated December 22, 1944; graduate study reported January 1945.",
          research_notes=TODA)
    amend("affiliations","honey-toda-umd-secretary-b958",organization_key=P+"umd",start_date=None,
          date_precision="Reported in work on January 27, 1945; no appointment date.",research_notes=TODA)
    amend("affiliations","honey-toda-manzanar-school-b958",organization_key=P+"manzanar-school",end_date=None,
          date_precision="Earlier Manzanar work recalled in January 1945; exact dates and pay terms unknown.",research_notes=TODA)
    recite("student-honey-toda-umd-b958","The December 22, 1944 commencement program lists Honey Mitsuye Toda as a B.A. candidate; the January newspaper reports the completed sociology degree.",
           "Not a job; neither date establishes a direct OSS sequence.",("toda-umd","toda-press"))
    recite("work-honey-toda-umd-b958","The January 27, 1945 Manzanar Free Press reports Toda working as a University of Maryland secretary while in graduate study.",
           "The January date is an observation, not the hire date or last civilian employment.",("toda-press",),("toda-umd",))
    recite("work-honey-toda-manzanar-b958","The Manzanar Free Press recalls Toda as secretary to the superintendent of schools while incarcerated.",
           "Earlier role without specific start or end dates. Incarceration itself is not employment.",("toda-press",),("toda-letter","toda-photo"))

    amend("affiliations","paul-todd-cornell-b958",organization_key=P+"cornell",date_precision="B.S. recorded as 1942 in the House biography; exact date unverified.",
          pre_oss_temporal_basis=EARLY,research_notes=TODD)
    amend("affiliations","paul-todd-signal-corps-b958",organization_key=P+"signal",start_date=None,end_date=None,
          date_precision="House biography covers combined 1942–45 service, not a specific Signal Corps term.",
          pre_oss_temporal_basis=OPEN,research_notes=TODD)
    recite("student-paul-harold-todd-cornell-b958","The House biography records a Cornell B.S. in 1942 for Paul Harold Todd Jr.",
           "Reserve accession in December 1942 is separate from graduation and activation.",("house",),("army",))
    recite("military-paul-harold-todd-signal-b958","The House biography records both Signal Corps and OSS service in the wartime period.",
           "The combined span does not date the Signal Corps term or establish its immediate relation to OSS.",("house",),("army","tech"))

    amend("affiliations","borislav-todorovic-royal-army-b958",organization_key=P+"royal-yugo",
          date_precision="Liaison activity documented in 1943, prior to the Washington observation; a dated transfer is unknown.",research_notes=YUGO)
    amend("affiliations","borislav-todorovic-embassy-b958",organization_key=P+"embassy",end_date=None,
          date_precision="Reported by May 1, 1944 and attested in 1944 diplomatic correspondence; no appointment or separation dates.",research_notes=YUGO)
    recite("identity-borislav-todorovic-b958",YUGO,"Wartime documents corroborate identity but do not establish the OSS relationship.",
           ("index","frus","yugo-letter"),("time",))
    recite("military-borislav-todorovic-embassy-b958","Todorovich was reported as assistant military attaché at Yugoslavia's Washington embassy by May 1944.",
           "The report and diplomacy attest the appointment; neither dates a U.S. or OSS post.",("time","frus"),("yugo-letter",))

    amend("affiliations","hans-tofte-united-states-army",organization_key=P+"army",start_date=None,end_date=None,
          date_precision="OSS transfer by February 18, 1943; original Army accession date not independently established.",
          claim_confidence="high",source_quality=C,research_notes=TOFTE)
    amend("affiliations","hans-tofte-british-soe",organization_key=P+"soe",role_title="British wartime assignment",end_date=None,
          date_precision="British service in 1941–42 per the Danish directory; precise posting dates unknown.",
          source_quality=C,research_notes=TOFTE)
    recite("immediate-hans-tofte-united-states-army","The U.S. Army was Hans Tofte's immediate affiliation before his OSS transfer by February 18, 1943.",
           "This is a latest documented transfer date, not an exact first Army entry date.",("cia-review","krak"),("army",),
           claim_confidence="high",source_quality=C)
    recite("other-pre-oss-hans-tofte-british-soe","The historical sources place Tofte in British wartime service before he entered the U.S. Army.",
           "Earlier Allied assignment, not the immediate OSS predecessor.",("cia-review","krak"),source_quality=C)

    amend("affiliations","ralph-toledano-new-leader-b959",organization_key=P+"new-leader",end_date=None,
          date_precision="Editor from 1940 in the biographies; exact departure before Army service is unknown.",research_notes=RALPH)
    amend("affiliations","ralph-toledano-army-b959",organization_key=P+"ralph-army",end_date=None,immediate_pre_oss=False,
          pre_oss_temporal_basis=EARLY,role_title="Army service; initial posting described as antiaircraft gunner",
          date_precision="April 1943 Army accession; timing of the antiaircraft assignment and subsequent transfer unknown.",research_notes=RALPH)
    recite("last-civilian-ralph-toledano-b959","The New Leader is the last documented civilian employer of Ralph de Toledano before Army service.",
           "The biographies place him at the magazine from 1940 and date wartime military entry later; no exact resignation is supplied.",
           ("ralph-wp","ralph-lat"),("army",))
    recite("immediate-ralph-toledano-army-b959","Ralph de Toledano initially served as an Army antiaircraft gunner. OSS later sent him to Cornell for language training.",
           "The initial assignment is earlier military service, not an established immediate handoff. Cornell training was OSS-sponsored, not earlier employment.",
           ("ralph-wp","ralph-lat"),("army",),claim_type="other_pre_oss_affiliation")

    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,_,note,_=ROWS[pos]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if pos in {(469,29),(469,32),(469,33),(469,40),(469,43),(469,45),(470,40)} else priority
        if pos in {(469,29),(469,33)}:
            u["replace_name_variants"]=True  # Candidate spellings belong in evidence, not established aliases.
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",
                 query_text=f'"{name}": Box 780 p. {pos[0]}/{pos[1]}; index, protected-field comparison and cited documentary searches.',
                 query_variant_type="box780_documentary_review",rejection_reasons=note or army_note(pos),
                 candidate_sources_rejected=int(pos in {(469,28),(469,29),(469,33),(469,34),(469,35),(469,39),(469,40),(469,44),(470,5),(470,6)}))

    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(v[0],v[1],notes="? Move t" if pos==(470,40) else "") for pos,v in ROWS.items()},
        pinned=PIN,literal=HITS,padded_misses=frozenset({(469,35)}),exact_misses=frozenset({(469,39),(470,5)}),
        spelling_checks={(469,29):("TOBY","GERALD","A"),(469,33):("TODD","ARTH","R","F")})
    return batch


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
