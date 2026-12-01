"""Close the remaining page 267 profiles with individual source-review outcomes."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1177-p267-close-"
OUT = ROOT / "research/evidence-page267-closeout_batch-1177_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

# Literal Army total, printed middle matches; None means outside census scope.
HELD = {
    1: ("Leon W Larson",434,(3,0),I,"Leon W. Larson, Leon W. Larsen, civilian OSS and period directories",
        "All three literal Army names disagree with W. Period occupational and institutional searches did not link a dated employer to the unnumbered civilian. The military references for others on this page cannot establish his service or work.",
        "Recover full middle name, locale and signed civilian career statement before using any directory.",()),
    2: ("N. Henry Larson",434,None,I,"N. Henry Larson, N. H. Larson, Henry N. Larson and Larsen, civilian records",
        "The source prints N. in the first-name column and Henry in the middle column. The single-letter given-name field is outside the bounded literal census; do not call it a negative match or invert the name in the index. No examined war or occupation record establishes the complete name.",
        "Verify the original full given name and earlier job before adopting an inverted name or an institutional namesake.",()),
    7: ("William F Larson",434,(59,1),I,"William F. Larson and Larsen; wartime lieutenant, earlier work and forest-service namesake",
        "One of 59 literal Larson Army names agrees on F. The adjacent-page Larsen captain's shorter field also failed to corroborate either identity. A 1971 foresters’ membership list is too late and does not link the same-name person to either OSS file.",
        "Compare the separate Boxes 433 and 434 signed dossiers and commission records. Keep both profiles and verify the earliest unit or employer independently.",("larson-foresters",)),
    8: ("Joseph D Larue",434,(0,0),I,"Joseph D. Larue, Joseph D. LaRue, T-3, Army engineer and wartime work records",
        "Both the exact Army field comparison and literal name search are negative. Other initials in the Army lists and a similarly initialized Vietnam-era entry do not fit the WWII filing. No naming variant has been established by a signed record.",
        "Confirm spelling, full middle name and number type in the signed technician file, then seek dated civilian work.",()),
    9: ("Melvin L Larue",434,(0,0),I,"Melvin L. Larue, Melvin LaRue and La Rue; PFC, enlistment and occupational sources",
        "The shortened comparison yielded no Army card and there is no literal Army name. Regional veteran and cemetery indexes identify other LaRue names or other branches, not this initialized private first class.",
        "Recover original field, complete L., branch and home region from the personnel file before attaching a wartime namesake.",()),
    10: ("Norman R Larum",434,(1,1),I,"Norman R. Larum, Norman Richard Larum, Army and association records, Montana institutional and work sources",
         "The CIA Reading Room periodical's later association listing names Norman R. Larum, but is not an original OSS personnel record. The one literal Army candidate has an agreeing R.; the shortened-field comparison does not corroborate it. A Montana water-rights decree gives a historical rights priority, not when the named claimant worked or his occupation.",
         "Verify the original commission, number type and civilian history. Do not infer farming from a later legal claim with an earlier priority date.",("larum-cia","larum-water")),
    11: ("John J Larus",434,(0,0),I,"John J. Larus/Larrus, John J. La Rus, captain and Army or Navy work records",
         "The officer-length field falls outside the bounded Army crosswalk and the literal census is empty. A later war reference to John Paul Larus has a different middle name. Searches on the surname alone do not identify a branch or civilian workplace.",
         "Check the original commission and full middle name, validate military branch and find prior duty or signed civilian employment.",()),
    12: ("Edmund Lasalle",434,(0,0),I,"Edmund and Edmond Lasalle, LaSalle and La Salle, period orders and earlier work",
         "No literal Army entry and no protected field to compare. The nearby Robert LaSalle is documented in the Marines; an Edmund reference in the same awards compilation names Edmund Burke. Neither supplies a history for this profile.",
         "Read the original first and last name, signatures, military or civilian status and earliest dated affiliation.",()),
    14: ("Arthur J Lasance",434,(0,0),I,"Arthur J. Lasance, Arthur J. La Sance, Army corporal, earlier work and North Russia roster",
         "The single zero-padded seven-digit comparison is only a spacing-level lead and not literal protected-field equality. The North Russia roster instead lists Corporal Arthur F. Lasance. The different initial and World War I context do not independently corroborate the OSS filer, the 1942 comparison, or any civilian job.",
         "Verify full J., printed field length and spelling in the signed folder and corroborate any dated service or occupation with a second source.",("lasance-wwi",)),
    15: ("Charles B Lascelles Jr.",434,(0,0),I,"Charles B. Lascelles Jr., Charles Lascelles and wartime work; Walsh Lascelles Company",
         "The shortened Army probe has no match, and there is no literal Army name. A 1933 Congressional Record entry names Charles B. Lascelles with Walsh Lascelles Co. but does not say Junior or give a role. The appearance is a disambiguation lead, not evidence that the indexed lieutenant worked there.",
         "Check the signed suffix, original commission and whether the 1933 signatory is the same person. Then seek a separate employment or company record.",("lascelles-congress",)),
    16: ("Elva V Laseman",434,(0,0),R,"Elva V. Laseman, Lasemann and Leseman; period clerical, school and civilian records",
         "No literal Army name; school, directory and wartime civilian searches did not establish a separate earlier appointment. The specific spelling and V. are retained instead of being assigned to a similarly named student or clerk.",
         "Obtain the CAF-2 application, confirm full V. and verify any employer directly against the signed start and end dates.",()),
    19: ("Murial E Laskoff",434,(0,0),I,"Murial E. Laskoff, Muriel E. Laskoff, Smithsonian art records and earlier employment",
         "The index prints Murial. The Smithsonian finding aid titles an item Muriel Laskoff, 1943. It does not give the initial E., document that the subject worked for the artist, or identify an OSS appointment. The cataloged portrait is a lead, not paid work.",
         "Verify the signed spelling, complete E. and former jobs in the application before considering whether the 1943 art item depicts the same person.",("laskoff-sova",)),
    20: ("Jerome J Laskowski",434,(2,0),I,"Jerome J. Laskowski, Jerome Laskowski and Laskowsky; civilian duties and wartime rosters",
         "The two literal Army entries disagree on the middle portion. Regional military and casualty searches produce other initialized Laskowski names rather than a second corroborating marker for the CAF-5 filer.",
         "Recover full middle name and original assignment; verify civilian employment without using a wartime namesake's unit.",()),
    21: ("Miriam Lasky",434,(0,0),I,"Miriam Lasky, Miriam Laski and Laskey; wartime government, institutional and occupational records",
         "No literal Army name. Institutional search results that mention a Miriam and a separately named Lasky, and much later exact-name references, do not establish this unnumbered civilian's identity or pre-OSS employer.",
         "Use the original CAF-4 application to verify complete name, earliest hiring name and dated career before assuming a name variant.",()),
    22: ("George A Lassale",434,(0,0),I,"George A. Lassale, LaSalle and La Salle; early civilian and military records",
         "No literal Army entry for Lassale. A 1961 local directory gives George A. LaSalle, but a different spelling and later locality are only an identity lead. The neighboring Edmund and Robert files do not establish a shared identity or previous employer.",
         "Verify signed spelling, full A., first appointment and a dated source for work before OSS.",("lassale-maplewood",)),
    23: ("Vincent Lassawski",434,(0,0),I,"Vincent Lassawski, Vincent Lassowski, Vincent Lasawski and Wincenty forms; war and civilian records",
         "The image prints Lassawski and the literal Army census has no entry. Alternate Polish or anglicized spellings return different people or incomplete records; the spelling alone provides neither a jurisdiction nor an employer.",
         "Check the original signature and any recorded alternate spelling or locality, then search dated work records for the established identity.",()),
    24: ("Henry L Lassucq",436,(0,0),"completed","Henry L. Lassucq, Henry L. Laussucq, Henri Laurent Laussucq, original poster, artist register, Free French committee and OSS",
         "The museum's legible poster is signed Henri Laussucq, with an additional U absent from the index and a web caption. The Salmagundi register independently gives Henri ‘Henry’ Laurent Laussucq, and the Truman Library and a 1945 newspaper directly connect the full initialized or English spelling to civilian OSS service. A French military archive inventories a 1944 dossier under Henri Laussucq. The sources establish this identity without changing the printed spelling.",
         "Compare Box 436 with SHD GR 28 P 4 384/190 for the first OSS date, any intervening assignment and a dated signed civilian work statement. Art authorship and board service do not establish pay or prove an immediate transfer.",
         ("france-poster","lassucq-salmagundi","lassucq-truman","lassucq-press","lassucq-shd")),
    25: ("Jacob Last",434,(0,0),I,"Jacob Last, Jakob Last and J. Last; Dutch institutional archives and wartime civilian work",
         "The Dutch institutional biography gives the writer Jef Last's full name as Josephus Carel Franciscus, not Jacob. The literary and military histories of Jef Last are not corroboration for this unnumbered civilian. No link to a documented alias was found.",
         "Verify original first name, country and dated previous work; do not adopt the Dutch writer's biography by surname or search alias.",("last-iish",)),
    29: ("Subedar LaTaung",435,(0,0),R,"Subedar LaTaung, La Taung and Lataung; South Asian rank references and British Burma service lists",
         "The index places Subedar in the first-name column; it may be a rank rather than a personal name. A Burma regimental history uses the rank but does not establish this person's earlier unit. No literal Army name or direct identity bridge supports a country, unit or work assignment.",
         "Check the original folder and any attached Allied rolls for the actual name, grade, unit and the effective date of any OSS attachment.",("lataung-burma",)),
    30: ("Beatrice S Latham",435,(0,0),R,"Beatrice S. Latham, Beatrice Latham and Laytham; period civilian appointments and directories",
         "The literal census has no result. Broader directory and wartime government searches do not link an exact S. to this CAF-5 filer. A directory mention without the middle name or dated OSS association is not employment evidence.",
         "Recover start date, full S., any documented earlier surname, and the original previous-employment declaration.",()),
    31: ("Iris L Latham",435,(0,0),I,"Iris L. Latham and Iris Latham, civilian office rosters, directories and wartime work",
         "No literal Army match. Occupational and institutional searches did not establish an earlier job for the complete name. The nearby Beatrice and Roy Latham filings do not indicate kinship or a common employer.",
         "Use the original civilian dossier for the complete L. and first workplace, with separate corroboration from local employment records.",()),
    32: ("Roy M Latham",435,(6,0),I,"Roy M. Latham, motor machinist notation as search context, Navy muster rolls and civilian trade",
         "The shortened Army comparison has no hit and none of six literal Army names agrees on M. This is not a Navy search result. Naval casualties and radio rosters did not link an exact initialized sailor to this filing. The source abbreviation is not a civilian occupation.",
         "Verify printed MOMMI against the signed Navy record, then recover the dated original rating, duty station and civilian work statement.",()),
    33: ("Arthur C Latina",435,(0,0),I,"Arthur C. Latina, Arthur Latina and La Tina; military captain, wartime employment and published rosters",
         "The six-character number is outside the Army field comparison and the literal census is empty. An exact initialized genealogy index lists a name without independently identifying the OSS captain or establishing work, so it is not used as evidence.",
         "Match the original commission, full C., military branch and prior role; limit future civilian searches to the documented chronology.",()),
    35: ("Joan M Latno",435,(0,0),I,"Joan M. Latno, Joan Latno, OSS index, declassified personnel forms and earlier civilian work",
         "A declassified CIA personnel form gives Joan Latno in a later context, with an unclear middle character in the accessible image. It does not independently establish the 1940s CAF-4 identity or any earlier employer. Modern namesakes do not provide identifying evidence.",
         "Verify original CAF-4 hiring record and full middle name, and ask for a dated civilian job before OSS. Do not move a later CIA role backward.",("latno-cia",)),
    39: ("Silvio J Laudadio",435,(1,1),I,"Silvio J. Laudadio, Silvio Laudadio, possible second lieutenant, military and occupational context",
         "The one literal Army name agrees on J., but the short field lies outside the ordinary comparison. Modern bare-name results do not confirm a wartime identity. Preserve the printed 20 LT notation without silently making it a commission record.",
         "Check the grade, full name and protected-field type in the original record, then find prior military assignment or dated civilian employment.",()),
    42: ("Serge B Laudau",435,(0,0),I,"Serge B. Laudau, Serge Laudau, Serge B. Landau, multilingual wartime records",
         "The source image prints Laudau; there is no literal Army result. Searches on Landau and partial wartime names yield records without the complete initialized name or a documented spelling bridge. No country, prior affiliation or employer follows.",
         "Compare original signature and any documented alias or language, then scope civilian and military sources to the identified person.",()),
    43: ("Edna E Lauderdale",435,(0,0),I,"Edna E. Lauderdale, Edna Lauderdale, period civilian appointments and newspapers",
         "No literal Army result. A later Texas newspaper contains the bare name Edna Lauderdale without a wartime link; period directory results can instead contain Lauderdale as a place or an unrelated name. No supplied source identifies work for the CAF-5 filer.",
         "Confirm full E., locale and dated signed work history before adopting contacts from newspaper mentions.",("edna-texas",)),
    45: ("Edmund J Laudie",435,(0,0),I,"Edmund J. Laudie, Edmund J. Lavoie, Rochester historical directories, separate index filings",
         "No literal Army name. The 1939 Rochester OCR juxtaposes a Laudie business reference and a different Edmund J. clerk entry; checking the layout refutes the apparent match. The 1942 directory lists other Laudie names, not supporting an Edmund job. The adjacent-page Lavoie filing remains separate.",
         "Compare the original Box 435 docket against the separate Lavoie filing. Confirm surname and locale before revisiting local employment records.",("laudie-roch39","laudie-roch42")),
}


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,267):
        raise ValueError("Use the pinned page 267 census and comparison.")
    rows={e["row"]:e for e in comparison["rows"] if e["page"]==267}
    for r in (8,9,10,14,15,32):
        item=rows[r]
        basis="exact_eight_digit" if r==8 else "seven_digit_zero_padded_lead"
        if (item["comparison_basis"],item["shared_identifier"],len(item["matches"]))!=(basis,False,int(r==14)):
            raise ValueError(f"Recheck the comparison at 267/{r}.")
        if r==14 and item["matches"][0]["name_conflict_class"]!="spacing_or_punctuation_only":
            raise ValueError("Do not transfer an occupation from the shortened 267/14 field.")
    remaining=db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=267 AND p.research_status='not_started'
    """).fetchall()
    if {r for (r,) in remaining}!=set(HELD):
        raise ValueError("Recheck the entire outstanding page cohort.")
    for group in ("p266-p267-william-f-larsen-larson-b619","p267-p268-edmund-j-laudie-lavoie-b619"):
        if db.execute("SELECT count(DISTINCT person_id) FROM person_entities WHERE possible_duplicate_group=?",
                      (group,)).fetchone()[0]!=2:
            raise ValueError(f"Recheck separate near-name records for {group}.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=267",
             archival_identifier="RG 226, Entry A1-224, Boxes 434–436",locator="Printed p. 267; original spelling and box retained"),
        dict(army,key=P+"army",locator="Pinned field comparison and bounded literal-name census; unavailable formats are not negative finds"),
        source(P+"larson-foresters","https://academic.oup.com/jof/article-pdf/69/9/609/63749803/jof_69_9_609.pdf#page=50",
               "Membership Directory of the Society of American Foresters",None,"Journal of Forestry","1971-09",
               "PDF image 50, same-name membership 26 years after OSS; not linked here",C),
        source(P+"larum-cia","https://www.cia.gov/readingroom/docs/CIA-RDP88-01315R000100500001-1.pdf#page=191",
               "Association of Former Intelligence Officers newsletter",None,"CIA Reading Room (released copy)",None,
               "PDF image 191, later association name listing; no enlistment date or employment",A),
        source(P+"larum-water","https://dnrc.mt.gov/_docs/water/adjudication/Basin76E/source_-76E.pdf#page=9",
               "Temporary preliminary decree on Rock Creek Basin 76E",None,"Montana Department of Natural Resources and Conservation",None,
               "PDF image 9, exact-name claimant and historical water priority; not earlier occupation",A),
        source(P+"lasance-wwi","https://militaryphs.org/articles/north_russia/web/index.html",
               "Roster of U.S. Army in North Russia",None,"Military Postal History Society",None,
               "Lasance, Arthur F., CPL, 339 F Company; different initial and earlier military cohort",C),
        source(P+"lascelles-congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1933-pt2-v76/pdf/GPO-CRECB-1933-pt2-v76-13.pdf#page=32",
               "Congressional Record: Senate, January 18, 1933","United States Senate","U.S. Government Publishing Office","1933-01-18",
               "Printed p. 2018 lists Charles B. Lascelles and Walsh Lascelles Co.; no Junior or job title",A),
        dict(source(P+"laskoff-sova","https://sova.si.edu/record/aaa.taylpren/ref1001","Muriel Laskoff, 1943",None,
                    "Archives of American Art, Smithsonian Institution","1943",
                    "Prentiss Taylor papers, series 6, image references 460–462",B),
             archival_identifier="AAA.taylpren ref1001"),
        source(P+"lassale-maplewood","https://www.digifind-it.com/maplewood/data/city-directories/1961/1961_p13.pdf#page=2",
               "Maplewood city directory, 1961",None,"Maplewood local history directory collection","1961",
               "PDF image 2; George A. LaSalle, a later name lead only",C),
        source(P+"france-poster","https://www.musee-armee.fr/fileadmin/user_upload/Documents/Communiques_Presse/MA_CP_Une_oeuvre_majeure_entre_dans_les_collections_du_musee_de_l_Armee_.pdf#page=3",
               "Musée de l’Armée acquisition dossier: France Forever",None,"Musée de l’Armée","2020",
               "PDF image 3, visual signature at lower left of the reproduced wartime France Forever poster: Henri Laussucq",B),
        source(P+"lafrance-committee","https://www.france-libre.net/comite-fl-usa/",
               "Le comité de la France Libre des États-Unis",None,"Revue de la France Libre, no. 126 / Fondation de la France Libre","1960-06",
               "Section ‘France Forever’, charter dated August 29, 1940 and initial board list including Henri Laussucq",B),
        dict(source(P+"lassucq-salmagundi","https://salmagundi.org/henri-henry-laurent-laussucq-1882-1975/",
                    "Henri ‘Henry’ Laurent Laussucq: artist and membership record",None,"Salmagundi Club",None,
                    "Membership field lists honorary resident artist member, 1927; English and French first name forms",B),
             archival_identifier="Salmagundi SAL.2010.81521"),
        dict(source(P+"lassucq-truman","https://www.trumanlibrary.gov/photograph-records/2014-3997",
                    "D-Day Advance Agent Honored by President Harry S. Truman","Associated Press","Harry S. Truman Presidential Library","1945-09-13",
                    "Item 2014-3997, White House photograph description identifies Henry Laussucq as Pittsburgh artist and OSS participant",B),
             archival_identifier="Truman Library 2014-3997"),
        source(P+"lassucq-appointments","https://www.trumanlibrary.gov/calendar/search?page=15",
               "Daily Appointments of Harry S. Truman, September 13, 1945",None,"Harry S. Truman Presidential Library","1945-09-13",
               "10:15 appointment, corroborates civilian OSS history and records earlier French Army service",A),
        source(P+"lassucq-press","https://argonnaute.parisnanterre.fr/media/60dfb2a4-8982-4543-8837-3c6344747811.pdf#page=4",
               "Stars and Stripes, September 1945, civilian OSS awards report",None,"L’Argonnaute / La Contemporaine","1945-09",
               "PDF image 4 explicitly uses Henry L. Laussucq and identifies civilian OSS service; first recruitment date not stated",C),
        dict(source(P+"lassucq-shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=346",
                    "Inventaire des dossiers individuels des agents des réseaux",None,"Service historique de la Défense",None,
                    "PDF image 346, inventory entry for Henri Laussucq, 1944",A),
             archival_identifier="SHD GR 28 P 4 384/190"),
        source(P+"last-iish","https://bwsa.socialhistory.org/biografie/last",
               "LAST, Josephus Carel Franciscus",None,"Biografisch Woordenboek van het Socialisme en de Arbeidersbeweging in Nederland / International Institute of Social History",None,
               "Full given names for the writer Jef Last, distinct from the printed Jacob",B),
        source(P+"lataung-burma","https://indiaburmasoldiers.co.uk/4th_burma_regt.htm","4th Burma Regiment",None,
               "India and Burma Soldiers historical resource",None,
               "Regimental account uses Subedar as a grade; no verified individual match",C),
        dict(source(P+"latno-cia","https://www.archives.gov/files/research/jfk/releases/2025/0318/104-10193-10069.pdf#page=69",
                    "Material reviewed at CIA headquarters: personnel forms",None,"National Archives, JFK Assassination Records Collection",None,
                    "PDF image 69, postwar Joan Latno form; no pre-OSS chronology",A),
             archival_identifier="104-10193-10069"),
        source(P+"edna-texas","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/bd4ce37d-a8fd-4051-a999-2a831a761598/content#page=10",
               "Lamesa newspaper, Edna Lauderdale mention",None,"Texas Tech University, Southwest Collection",None,
               "PDF image 10; no independently documented OSS identity or earlier work",C),
        source(P+"laudie-roch39","https://www.libraryweb.org/rochcitydir/images/1939/1939g-i.pdf#page=94",
               "Rochester city directory, 1939, G–I",None,"Central Library of Rochester and Monroe County","1939",
               "PDF image 94; OCR juxtaposes separate directory entries; rejected as evidence for Edmund Laudie",C),
        source(P+"laudie-roch42","https://www.libraryweb.org/rochcitydir/images/1942/1942j-l.pdf#page=69",
               "Rochester city directory, 1942, J–L",None,"Central Library of Rochester and Monroe County","1942",
               "PDF image 69; the Laudie heading and Edmund mention do not belong to the same line",C),
    ]
    cases={}
    for r,(name,box,expected,status,_,reason,action,refs) in HELD.items():
        count=census["counts_by_printed_row"].get(str(r))
        if (None if count is None else (sum(count.values()),count.get("middle_agrees",0)))!=expected:
            raise ValueError(f"Recheck literal census at 267/{r}.")
        identity="high_confidence" if r==24 else "ambiguous" if status==I else "unresolved"
        cases[r]=(name,box,"not_started",0,identity,status,None,reason,f"Box {box}: {action}",("army",*refs),[])
    orgs=[
        dict(supplied_organization(db,"french-army","71c2f723-69fe-5ac5-915a-7218486ae95c","French Army"),key=P+"french-army"),
        dict(key=P+"salmagundi",canonical_name="Salmagundi Club",historical_name="Salmagundi Club",
             organization_type="artists’ club",sector="arts_and_culture",city="New York",state_or_region="New York",country="United States",
             normalization_notes="Artist membership as listed by the club; membership alone is not employment."),
        dict(key=P+"france-forever",canonical_name="France Forever",historical_name="France Forever",aliases=["France Quand Même"],
             organization_type="Free French support committee",sector="labor_nonprofit_and_religion",city="New York",
             state_or_region="New York",country="United States",
             normalization_notes="U.S. support organization founded in 1940; distinct from the French armed services or the similarly titled periodical and artworks."),
    ]
    old=cases[24]
    cases[24]=(*old[:6],["Henry L. Laussucq","Henri Laurent Laussucq","Henry Laurent Laussucq"],*old[7:10],[
        result("french-army","French Army","Served in the French Army","military_assignment","high",A,
               "World War I; no rank, unit or exact dates stated","documented_prewar",
               "The White House appointment record describes Laussucq’s French Army service in World War I.",
               "The appointment record distinguishes his earlier Army service from later civilian OSS service; it supplies no posting or end date.",
               ("lassucq-appointments",),("lassucq-truman",)),
        result("salmagundi","Salmagundi Club","Honorary resident artist member","professional_affiliation","high",B,
               "Membership record dated 1927; duration not stated","documented_prewar",
               "Salmagundi’s artist register lists Henri ‘Henry’ Laurent Laussucq as an honorary resident artist member in 1927.",
               "The club’s record gives an affiliation, not salary, a degree or an employer.",
               ("lassucq-salmagundi",),("lassucq-truman",),start="1927",location=("New York","New York","United States")),
        result("france-forever","France Forever","Charter signatory and member of the first board","professional_affiliation","high",B,
               "First board listed with charter dated August 29, 1940; end date unknown","documented_prewar",
               "The Fondation de la France Libre’s account lists Henri Laussucq among the charter signatories and members of France Forever’s first board.",
               "The board listing is dated by the 1940 charter, and his signed wartime poster corroborates work for the group. Neither establishes pay, an end date or an immediate transition to OSS.",
               ("lafrance-committee",),("france-poster","lassucq-truman"),start="1940-08-29",location=("New York","New York","United States")),
    ])
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,page=267,
               reviewer="Before OSS: bounded field review, original directory layout and individual archive referrals")
    urls={d["key"][len(P):]:d["stable_url"] for d in docs}
    for attempt in b["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        query,reason=HELD[r][4:6]
        attempt.update(query_text=f"Printed p. 267/{r}: {query}; OSS index and bounded Army review.",
                       query_variant_type="archival_research_and_disambiguation",rejection_reasons=reason)
        refs=[urls[k] for k in cases[r][9] if k!="army"]
        if refs:
            attempt["research_notes"]+=" Reviewed context: "+"; ".join(refs)+"."
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
