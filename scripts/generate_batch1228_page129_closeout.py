"""Record the last first inspections on page 129 and distinguish treasury and Army pathways."""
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
from scripts.list_source_inspection_gaps import select_gaps

P = "b1228-p129-close-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page129-closeout_batch-1228_2026-12-01.json"
REVIEWER = "Before OSS: documented Treasury employment, Dartmouth and Army chronology, and page 129 dossier leads"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
CENSUS = {1:(0,0,0),5:(73,4,3),6:(1,1,0),9:(0,0,0),11:(1,0,0),15:(0,0,0),16:(0,0,0),17:(1,0,0),
          18:(0,0,0),19:(0,0,0),20:(1,1,0),21:(1,1,0),23:(0,0,0),24:(1,0,0),25:(0,0,0),26:(0,0,0),
          27:(0,0,0),29:(2,0,0),30:(171,4,4),32:(6,1,0),33:(19,0,1),34:(2,0,0),35:(0,0,0),36:(0,0,0),
          37:(3,0,0),40:(0,0,0),41:(32,5,3),44:(15,0,0),45:(25,2,0),46:(0,0,0)}
PRESS = {5:("sn94050542/1937-06-03/ed-1/?sp=1",),
         30:("sn82014085/1944-02-07/ed-1/?sp=7","sn82016181/1936-11-23/ed-1/?sp=2","sn83045462/1945-12-19/ed-1/?sp=47",
             "sn86075272/1920-03-18/ed-1/?sp=11","sn86075272/1937-01-22/ed-1/?sp=5"),
         33:("sn83020847/1941-08-28/ed-1/?sp=14","sn83030272/1891-01-05/ed-1/?sp=6"),
         44:("sn83045462/1954-08-15/ed-1/?sp=63","sn92070146/1939-12-13/ed-1/?sp=6")}

# Each open case records the inspected comparison, independent candidate
# outcome where available, and a distinguishable next archival question.
HOLDS = {
 1: ("Isabel S Durkee",207,W,R,"Isabel S./Isabel Durkee; Sides search expansion and period employment, school and OSS checks.",
     "No literal Army hit. The proposed Sides expansion surfaced in a family compilation, but no period service, occupation or independently corroborated locality selects that candidate.",
     "Find the signed full S. and appointment, then check contemporary business or school records in the documented locality.",()),
 5: ("John T Durkin",207,F,I,"John T./John Durkin, 1937 newspaper pointer, Army field and veteran comparison.",
     "Four of 73 literal Army entries give T. and three omit a middle marker. The comparison-only padded field returns no hit. A WWII staff sergeant in the Colorado transcription is not independently linked, and the saved article did not open.",
     "Verify the field type, full T. and first duty. Compare both newspaper and veteran records with an independent locality before attributing work.",("durkin-vet",)),
 6: ("Edward F Durrenberg",207,W,I,"Edward F./Edward Durrenberg and Dürrenberg spelling discovery; Army, wartime employer and campaign searches.",
     "One literal Army name gives F., but no separate service or locality marker links the unnumbered original to that result. Similar spellings alone do not establish nationality or employment.",
     "Check signed family-name spelling, full F., branch and first posting, then use an independently dated civilian record.",()),
 9: ("Alfred M D'Urso",207,I,I,"Alfred M. D’Urso and D Urso/Durso spelling; compare separately printed Alfio M. and earlier Army lead.",
     "No literal Army match for Alfred M. The nearby Alfio original has a spacing-only Army comparison not present for Alfred. Neither form is established as a variant of the other.",
     "Order both signed folders; compare locality, first service and field type before considering a link. Do not transfer Alfio’s Army category.",()),
 11: ("Albert Duryee",207,I,I,"First Albert Duryee; six-character index field, both original filings, and same-name veterans and university searches.",
      "This first original has a distinct six-character protected field, outside both pinned Army comparison formats. The Army name census does not select between the two originals. The earlier Albert P. Duryee source names a WWI Medical Corps candidate, not independently this filing.",
      "Check this folder’s signed full name and short field separately from the numbered Army match for the second filing. Verify first service and prewar occupation.",
      ("duryee-wwi",)),
 15: ("Georges J Dusser",207,W,I,"Georges J./Georges Jean Dusser; French officer and resistance inventories, dated employment and OSS linkage.",
      "The French service inventory names Georges Jean Dusser in a WWII resistance dossier, but does not give the OSS lieutenant-colonel grade. The earlier directory and officer results include differently named people; no occupation or employer can be transferred.",
      "Compare the original Box 207 file with French GR 16 P 205483. Obtain signed name, branch, grade and dates before assigning either work or service.",("dusser-shd",)),
 16: ("Elmer J Dustin",207,W,R,"Elmer J./Elmer Dustin, wartime Army and 1940–43 work or college searches.",
      "No literal Army match or dated civilian institution independently connected to the exact initialized filing. Do not use the separately indexed Blaine or other Dustin listings.",
      "Seek full J., original appointment and date, then a local employment or student record.",()),
 17: ("Blaine Dustin Jr.",207,W,I,"Blaine Dustin Jr./Blaine Dustin, wartime affiliation and Army names with suffix.",
      "One literal Army name does not independently confirm the indexed Jr., service, or a pre-OSS employer. The Army record has no unique field available for comparison with this original.",
      "Identify the signed full name, suffix, wartime locality and first posting; corroborate any job with a separate dated source.",()),
 18: ("Henry Dutey",207,W,I,"Henry/Henri Dutey, captain, French military and diplomatic inventories and wartime work searches.",
      "French files index a Captain Henri Léon Dutey in artillery and a Henry Dutey in the postwar German and Austrian administration series. The records do not link either to the OSS filing; a separate U.S. award transcription names a French lieutenant for World War I.",
      "Find the signed nationality, name and wartime date, compare GR 8 YE 84809 and diplomatic file 1PL 1480, and verify any earlier appointment.",
      ("dutey-shd","dutey-mae","dutey-award")),
 19: ("Elsee D Dutton",207,W,R,"Elsee/Elsie D. Dutton, Army names and wartime civilian work or school search.",
      "No literal Army result. Elsie is a search spelling only; neither this alternate spelling nor a similarly named Dutton supplies an independent appointment or prior workplace.",
      "Verify the signed given-name spelling and full D., first appointment, and a separately dated locality.",()),
 21: ("Charles H Duttweiler",208,W,I,"Charles H./Charles Duttweiler, veteran, radio-school and wartime records.",
      "One literal Army name gives H. The Santa Fe cemetery transcription names Charles H. Duttweiler, while a period radio publication supplies a much later same-name lead. Neither bridges the unnumbered filing to a dated work record.",
      "Check the signed name and first assignment, compare the veteran's locality and branch, and seek a separate employer record before using radio as an occupation.",
      ("duttweiler-vet","radio")),
 23: ("Susan B Duval",208,W,R,"Susan B./Susan Duval and Duvall discovery, wartime student and employer search.",
      "No literal Army match. A later alumni bulletin's Susan Duval is in the Class of 1968 and has no independently documented connection to this filing. The wartime French Duval folders do not identify Susan.",
      "Confirm the signed B., name spelling and first status, then check institutional sources in the independently dated locality.",("duval-class",)),
 24: ("Vincent Duvall",208,W,I,"Vincent Duvall/Duval, Texas wartime press, Army literal name and earlier work.",
      "One literal Army match is not independently linked to the unnumbered filing. A 1944 Texas notice identifies a same-name visitor without establishing work, military branch, or an OSS assignment.",
      "Verify the signed name and stable locality, then compare wartime Texas and Army records against independently dated first duty.",("texas-duvall",)),
 25: ("John V Duyne",208,W,R,"John V. Duyne, John Van Duyne as discovery expansion, period engineering and OSS context.",
      "No literal Army hit. A professional profile identifies a John Van Duyne in a 1963 engineering post; it does not connect the indexed spelling to the engineer or document earlier work.",
      "Establish whether V. is a middle token or surname particle and confirm the signed locality and first appointment; do not adopt the modern job.",
      ("ieee-duyne",)),
 26: ("Felix Dworak",208,W,R,"Felix Dworak/Dvořák/Dvorak, French and Austrian collections, Army and wartime employment.",
      "No literal Army hit or independently linked work. Austrian sources mention other Dworak entries or other Felix entries, neither a dated match to this filing. Do not assume nationality or a diacritic.",
      "Check signed full name, nationality and first appointment; search the corresponding archive with corroborated identity markers.",()),
 27: ("Frances C Dwork",208,W,I,"Frances C./Frances Dwork, wartime Virginia official indexing and civilian government workplace searches.",
      "No literal Army name match. A 1943 Fairfax index identifies an uninitialized Frances Dwork without occupation or an OSS connection. It cannot establish an alternate surname for Frances C. or establish a link to the neighboring Irving Dwork filing.",
      "Verify the signed full C., name variants and original appointment. Determine whether the Fairfax locality agrees before searching employment records.",
      ("fairfax",)),
 29: ("Andrew R Dwyer",208,W,I,"Andrew R./Andrew Dwyer, war rosters, Army and period civilian occupation searches.",
      "Neither of two literal Army names gives R. No other corroborated locality or first posting distinguishes the filing from other wartime Dwyer names.",
      "Seek the signed full R., branch and first duty; require independently documented locality before matching a candidate.",()),
 30: ("John C Dwyer",208,F,I,"John C./John Dwyer, period newspaper pointers, WWII award names and Army literals.",
      "Four of 171 literal Army names give C. and four omit the middle. All five saved newspaper pointers could not be opened. One wartime award list has the same initialized name but no independent basis to link its recipient to this filing.",
      "Verify full C., rank and first posting, then read newspaper images with contemporary corroborating identifiers.",("dwyer-award",)),
 32: ("Louis E Dwyer",208,W,I,"Louis E./Louis Dwyer, first lieutenant, WWII Army and military identification.",
      "One of six literal Army names gives E.; the original supplies a lieutenant grade but no independently matched branch, locality or date. Separate Dwyer and Durow roster entries do not establish this officer’s work.",
      "Request signed commission and first order, and separately document the locality and pre-service employment.",()),
 33: ("Michael T Dwyer",208,F,I,"Michael T./Michael Dwyer, two New Jersey historical pointers and exact names in Army.",
      "None of 19 Army names gives T.; one omits the middle. Neither saved image could be opened. A separate 1876 state roster lists a Michael T. Dwyer, which cannot identify the World War II filing.",
      "Confirm signed full T. and wartime location, then check the 1941 newspaper and distinguish the nineteenth-century namesake.",("dwyer-1876",)),
 35: ("Isabel Dyar",208,W,R,"Isabel Dyar and initialized variants, separate Swiss and period U.S. checks.",
      "No literal Army name match and no wartime occupational record independently identifies Isabel. The Treasury memo is about the separately filed Charles B. Dyar and supplies no job or identity evidence for Isabel.",
      "Seek signed full name, independent locality and individual appointment; do not associate her with Charles's federal role or assume a relationship.",()),
 36: ("George F Dyas",208,W,I,"George F./George Dyas, period Iowa references, Army comparator and WWII employer searches.",
      "No literal Army hit. An Iowa landowner compilation gives the same initialized name, but is far earlier than the index and supplies no corroborating wartime identifier or occupation.",
      "Identify signed full F., wartime location and service milestone; examine contemporaneous records before using the Iowa lead.",("dyas-iowa",)),
 37: ("James Dyas",208,W,I,"James Dyas and separate James H. Dyas filing; Army literal census and contemporary war searches.",
      "Three literal Army names remain possible; James H.'s matched reserve field belongs to that other filing, not to this uninitialized original.",
      "Compare both signed files and independently establish unit, locality and full name before considering a merge or occupation.",()),
 40: ("Willie G Dyck",208,W,R,"Willie G./William or Wilhelm Dyck discovery; exact Army comparison, wartime work and historical references.",
      "No literal or exact field Army match. The similar German and English given names are search variants only; available same-name sources do not establish nationality, military branch or job.",
      "Confirm the protected field type, signed name and dated first appointment; then look for an independently corroborated earlier role.",()),
 41: ("Charles E Dye Jr.",209,W,I,"Charles E. Dye Jr./Charles Dye, WWII Army exact field and suffix variants.",
      "No exact protected-field Army hit. Five of 32 literal Army names give E. and three omit middle information. A suffix and common name alone cannot select a service or civilian record.",
      "Verify signed Jr. and full E., branch, field type and dated locality before selecting a military or civilian candidate.",()),
 44: ("Harry J Dyer",209,F,I,"Harry J./Harry Dyer, first duty and workplace searches, two saved newspaper images.",
      "None of 15 literal Army names gives J. Both saved newspaper images could not be opened. Exact initialized names in later indexes do not independently identify the OSS filing.",
      "Verify the signed full J., locality and first appointment; inspect each saved article before using or dismissing its career details.",()),
 45: ("Kenneth R Dyer",209,W,I,"Kenneth R./Kenneth Dyer, wartime Army and institutional rosters.",
      "Two of 25 literal Army names give R. Neither matches an independent date or locality from the filing. A differently initialized veteran cannot be substituted.",
      "Identify signed full R., branch and first duty, then check dated institutional or occupation evidence.",()),
 46: ("Gladys P Dyevik",208,W,R,"Gladys P./Gladys Dyevik, Dyevik spelling discovery, wartime occupation and institutional searches.",
      "No literal Army match or corroborated period civilian occupation. No alternate surname or national origin is established by the distinctive spelling.",
      "Request the original signed full P., first posting, position and dated employment details.",()),
}


def build(db, comparison, census, started, completed):
    pin = (ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,129) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use pinned page 129 inputs and ordered timestamps.")
    pending = select_gaps(db,page=129,limit=46)
    if pending["people_matching"] != 30 or {p["row_in_page"] for p in pending["people"]} != CENSUS.keys() or (
        HOLDS.keys() | {20,34}
    ) != CENSUS.keys():
        raise ValueError("Recheck the exact page 129 closeout population.")
    before = db.execute("""SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN research_attempts a USING(person_id) WHERE s.source_page=129""").fetchall()
    for row,count in CENSUS.items():
        d = census["counts_by_printed_row"][str(row)]
        prior = [(engine,outcome,n) for r,engine,outcome,n in before if r==row]
        expected = [("loc","candidate_found" if row in PRESS else "no_result",0)]
        if row==11:
            expected += [("loc","planned",0)]
        if (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0)) != count or sorted(prior)!=sorted(expected):
            raise ValueError(f"Recheck Army census and prior discovery at 129/{row}.")
    compared = {r["row"]:(r["comparison_basis"],len(r["matches"]))
                for r in comparison["rows"] if r["page"]==129 and r["row"] in CENSUS}
    if compared != {5:("seven_digit_zero_padded_lead",0),20:("seven_digit_zero_padded_lead",0),
                    40:("exact_eight_digit",0),41:("exact_eight_digit",0)}:
        raise ValueError("Recheck applicable protected-field comparisons.")
    lengths = db.execute("""SELECT source_row_number,length(serial_number_normalized) FROM source_records
        WHERE source_page=129 AND source_row_number IN (11,12) ORDER BY 1""").fetchall()
    if lengths != [(11,6),(12,8)]:
        raise ValueError("The shorter first Duryee field and exact second field must be distinguished.")
    for row,paths in PRESS.items():
        found = db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=129 AND s.source_row_number=? AND c.candidate_type='source'""",(row,)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+path,"unreviewed") for path in paths):
            raise ValueError(f"Recheck the saved newspaper pointers for 129/{row}.")
    idx,army,*_ = official()
    docs = [dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=129",
                 archival_identifier="RG 226, Entry A1-224, boxes 207–209",
                 locator="Printed p. 129, original names, grades and distinct Duryee fields; protected values withheld"),
            dict(army,key=P+"army",locator="Pinned Army literal name census and applicable exact and comparison-only field checks")]
    sources = (
      ("durkin-vet","https://www.interment.net/united-states/colorado/veterans-burials/records.php?page=442",
       "Colorado veteran burial transcription",None,"Interment.net",None,"John T. Durkin, WWII Army staff sergeant; no verified OSS link",C,None),
      ("duryee-wwi","https://www.gpbarchives.org/wp-content/uploads/2017/06/1918_March.pdf#page=42",
       "The Crescent of Gamma Phi Beta, March 1918",None,"Gamma Phi Beta Archives","1918-03",
       "PDF image 42; lists Albert P. Duryee in the Medical Corps in WWI",C,None),
      ("dusser-shd","https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_D.pdf#page=799",
       "Resistance service files, surname D","Service historique de la Défense","Musée de la Résistance en ligne",None,
       "PDF image 799, Georges Jean Dusser; this pointer is not the signed OSS dossier",A,"SHD GR 16 P 205483"),
      ("dutey-shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2020-01/SHDGR_REP_8YE_A-E.pdf#page=616",
       "Inventory of individual officer files, GR 8 YE","Service historique de la Défense","Service historique de la Défense",None,
       "PDF image 616, Henri Léon Dutey, artillery captain; no OSS linkage",A,"SHD GR 8 YE 84809"),
      ("dutey-mae","https://archivesdiplomatiques.diplomatie.gouv.fr/media/5bacc0b5-b421-44f0-92d2-9fdd99d251b6.pdf#page=158",
       "Affaires allemandes et autrichiennes, personnel français, 1945–1955","Archives diplomatiques",
       "French Ministry for Europe and Foreign Affairs",None,"PDF image 158, Henry Dutey inventory row; postwar context",A,"1PL 1480"),
      ("dutey-award","https://valor.militarytimes.com/recipient/recipient-18605/",
       "Henri Dutey, Distinguished Service Medal citation","United States Army","Military Times Hall of Valor",None,
       "Citation identifies a French Army lieutenant for World War I, not independently this OSS captain",A,None),
      ("duttweiler-vet","https://www.interment.net/united-states/new-mexico/santa-fe-county/santa-fe/santa-fe-national-cemetery/records.php?page=163",
       "Santa Fe National Cemetery transcription",None,"Interment.net",None,"Charles H. Duttweiler entry; no evidence of transfer or employer",C,None),
      ("radio","https://www.worldradiohistory.com/Archive-National-Radio-News/NRI-Jounal-1971-09-10.pdf#page=31",
       "NRI Journal, September–October 1971",None,"World Radio History","1971",
       "Image 31, Charles H. Duttweiler entry; not a wartime occupational record",C,None),
      ("duval-class","https://bcacs.org/wp-content/uploads/2018/06/Alumni-Newsletter-Spring-2015.pdf#page=13",
       "Alumni Newsletter, Spring 2015",None,"Battle Creek Area Catholic Schools","2015",
       "Image 13, Susan Duval, Class of 1968; no verified World War II identity",B,None),
      ("texas-duvall","https://newspapers.swco.ttu.edu/bitstreams/562fe60f-6aef-44e7-921e-e03e11031727/download#page=8",
       "The Burkburnett Star, May 4, 1944",None,"Texas Tech University Libraries","1944-05-04",
       "Image 8, Vincent Duvall visitor reference without employment or military identity",C,None),
      ("ieee-duyne","https://ethw-images.s3.us-east-va.perf.cloud.ovh.us/ethw/3/3d/IEEE_1963-12_OCR.pdf#page=7",
       "Meet the Officers",None,"IEEE / Engineering and Technology History Wiki","1963-12",
       "Image 7, John Van Duyne and his postwar employment, no match to indexed first duty",B,None),
      ("fairfax","https://www.fairfaxcounty.gov/circuit/sites/circuit/files/assets/documents/pdf/hrc/marriage-book-index-1853-1957-brides.pdf#page=109",
       "Fairfax County historical marriage index","Fairfax Circuit Court","Fairfax County",None,
       "PDF image 109, uninitialized Frances Dwork appears in 1943; no occupational marker",A,None),
      ("dwyer-award","https://homeofheroes.com/wp-content/uploads/2023/04/Major-Military-Awards-ALL-0422.pdf#page=148",
       "Major military awards name listing",None,"Home of Heroes",None,
       "Image 148, John C. Dwyer, Silver Star; no correspondence to unnumbered OSS file",C,None),
      ("dwyer-1876","https://dspace.njstatelib.org/server/api/core/bitstreams/5274db90-fab4-4106-a142-8a9296da6ba2/content#page=26",
       "Report of the Adjutant-General of New Jersey for 1876","New Jersey Adjutant-General","New Jersey State Library","1876",
       "Image 26, exact initialized name more than six decades before WWII",A,None),
      ("dyas-iowa","https://www.genealogytrails.com/iowa/jackson/landowners1913plat.html",
       "Jackson County landowner index from 1913 plat",None,"Iowa Genealogy Trails",None,
       "George F. Dyas entry in 1913 landowner compilation; not work evidence or an OSS tie",C,None),
      ("dutton-directory","https://archive.dartmouthalumnimagazine.com/article/1943/2/1/dartmouth-war-directory",
       "Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1943-02",
       "February additions, Wilmer C. Dutton Jr., Army of the United States",B,None),
      ("dutton-campus","https://archive.dartmouthalumnimagazine.com/article/1942/1/1/upperclass-officers",
       "Upperclass Officers",None,"Dartmouth Alumni Magazine","1942-01",
       "Named Wilmer Coffman Dutton Jr. among 1942 upperclass officers",B,None),
      ("dutton-letter","https://archive.dartmouthalumnimagazine.com/article/1945/5/1/1942",
       "Class Notes 1942",None,"Dartmouth Alumni Magazine","1945-05",
       "Contemporary account of Dutton’s letter on earlier qualifications, later parachute training and duty; does not name first OSS date",C,None),
      ("dutton-post","https://www.washingtonpost.com/archive/local/2009/03/12/chairman-of-urban-planning-agencies/c550cc8d-a5c7-4028-bc5d-4a274c762262/",
       "Chairman of Urban Planning Agencies",None,"The Washington Post","2009-03-12",
       "Career paragraph identifies full name, Dartmouth government degree, and later Army and OSS service",C,None),
      ("dutton-md","https://msa.maryland.gov/megafile/msa/speccol/sc5300/sc5339/000113/015000/015807/unrestricted/20121643e-007.pdf#page=10",
       "Wilmer C. Dutton Jr. memorial",None,"Maryland State Archives (digitized newsletter)","2009",
       "PDF image 10, Dartmouth, Army engineering and wartime OSS service; repeats some obituary details",C,None),
      ("dutton-golf","https://apps.cincinnatilibrary.org/citydirectory/WilliamsCincinnatiDirectory_1930-31_Pt02.pdf#page=274",
       "Williams Cincinnati directory, 1930–31","Williams Directory Company","Cincinnati and Hamilton County Public Library","1930",
       "PDF image 274, same-name miniature-golf listing, not the 1942 Dartmouth student",C,None),
      ("treasury-36","https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-38-634610/content/fulltext/morgenthau-diaries-0049",
       "Treasury memorandum on personnel in foreign offices","United States Department of the Treasury",
       "Henry Morgenthau Jr. Diaries / FRASER, Federal Reserve Bank of St. Louis","1936-10-09",
       "Vol. 38 part 2, printed pp. 347–349, item 14: Special Employee in Bureau of Narcotics and proposed change in designation",A,
       "Morgenthau Diaries, vol. 38, pt. 2, pp. 347–349"),
      ("treasury-42","https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/volume-507-635087/content/fulltext/morgenthau-diaries-0729",
       "Treasury letter requesting accreditation of its representatives abroad","United States Department of the Treasury",
       "Henry Morgenthau Jr. Diaries / FRASER, Federal Reserve Bank of St. Louis","1942-03-13",
       "Vol. 507 part 2, printed p. 323, names Dyar among Treasury employees and proposes Bern accreditation",A,
       "Morgenthau Diaries, vol. 507, pt. 2, p. 323"),
      ("dyar-bern","https://theses.fr/2013BELF0010.pdf#page=199",
       "Les échanges de l’ombre","Christian Rossé","Université de Neuchâtel / theses.fr","2013",
       "PDF image 199, Bern section identifies Charles B. Dyar among the OSS collaborators",C,None),
      ("barth","https://www.kommunismusgeschichte.de/fileadmin/user_upload/10Barth_2002.pdf#page=73",
       "Die Field-Affäre","Bernd-Rainer Barth","Bundesstiftung Aufarbeitung (digital copy)","2002",
       "PDF image 73, note 227, dates Dyar’s arrival and describes his financial-attaché cover; not an appointment order",C,None),
      ("dyar-older","https://afsa.org/sites/default/files/fsj-1930-10-october_0.pdf#page=25",
       "The Foreign Service Journal, October 1930","American Foreign Service Association",
       "American Foreign Service Association","1930-10","PDF image 25, obituary of earlier Charles B. Dyar in Treasury service",C,None),
    )
    for k,url,title,creator,pub,when,locator,quality,ident in sources:
        record = source(P+k,url,title,creator,pub,when,locator,quality)
        if ident:
            record["archival_identifier"] = ident
        docs.append(record)
    orgs = [dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
       ("army-org","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
       ("dartmouth","876621b2-b018-55a7-800e-242fe98b2deb","Dartmouth College"),
       ("treasury","d2e4efe8-b2f7-557b-b653-d3f32d265c2c","United States Department of the Treasury"),
       ("federal-narcotics","d84eaf5d-9387-50dc-9f2b-29506097711d","Federal Bureau of Narcotics"),
    )]
    cases = {r:(name,box,old,2 if r==11 else 1,"ambiguous" if state==I else "unresolved",state,None,reason,
               f"Box {box}: {follow}",("army",)+context,[])
             for r,(name,box,old,state,query,reason,follow,context) in HOLDS.items()}
    cases[12] = ("Albert Duryee",207,I,2,"ambiguous",I,None,
                 "Correction to the preceding comparison’s wording: the first Albert Duryee original is not unnumbered. It carries a separate six-character field outside the pinned comparison formats. The exact Army comparison concerns only the second original.",
                 "Box 207: examine both signed records, including the meaning of the shorter first field, before inferring a merge or civilian role.",("army",),[])
    cases[20] = ("Wilmer C Dutton",208,W,1,"high_confidence","occupation_only_found",["Wilmer Coffman Dutton Jr.","Wilmer C. Dutton Jr."],
                 "The unusual initialized name and Dartmouth's contemporary full suffixed name are reinforced by the wartime Army directory and the full-name account of OSS service. The comparison-only padded field returned no Army hit. The 1930 Cincinnati business lead is not the much younger Dartmouth student.",
                 "Box 208: obtain the signed field and engineering and OSS assignment orders. Establish any paid work before his Army entry; the dates in the wartime reports do not determine the last unit.",
                 ("army","dutton-letter","dutton-golf"),[
      result("dartmouth","Dartmouth College","Undergraduate; government degree","student","high",B,
             "Contemporary January 1942 listing; degree reported in 1942","documented_prewar",
             "Dartmouth names Wilmer Coffman Dutton Jr. in its 1942 upperclass officers, and two later notices give his government degree in 1942.",
             "Student governance and the degree document education, not university employment or continuous attendance dates.",
             ("dutton-campus","dutton-post","dutton-md"),end="1942",location=("Hanover","New Hampshire","United States")),
      result("army-org","Army of the United States","Army service before documented OSS wartime duty","military_assignment","high",B,
             "Listed as Army by February 1943; exact first OSS and unit dates not established","documented_prewar",
             "Dartmouth’s February 1943 directory puts Dutton in the Army of the United States. His later letter distinguishes earlier qualifications from later parachute training and duty, and his obituary names OSS.",
             "The directory does not establish which branch or unit he joined first or which assignment immediately preceded OSS; the reported engineering role has no specific order date.",
             ("dutton-directory","dutton-letter","dutton-post"),("dutton-md",)),
    ])
    cases[34] = ("Charles B Dyar",208,W,1,"high_confidence","documented_prewar_employer_found",None,
                 "Two contemporaneous Treasury records give the exact distinctive name and the agency’s Paris and Bern context. Independent histories name him in the Bern OSS office and describe the financial-attaché connection. The earlier namesake in Treasury service died in 1930; do not assign the latter's consular career.",
                 "Box 208: examine the signed appointment, Treasury personnel action, and original OSS/COI orders. Verify when accreditation took effect and which Treasury duties continued while he assisted OSS.",
                 ("army","dyar-older"),[
      result("federal-narcotics","Bureau of Narcotics","Special Employee","employment","high",A,
             "Job stated as current in the October 9, 1936 memorandum; exact appointment and end dates unknown",
             "documented_prewar",
             "The October 1936 Treasury memorandum lists Charles B. Dyar as a Special Employee of the Bureau of Narcotics, and recommends a change in his designation in Paris.",
             "The current payroll designation is explicit. The recommended change is not proof of a signed appointment, uninterrupted service, or the final pre-OSS role.",
             ("treasury-36",),("treasury-42","dyar-older","dyar-bern"),location=("Paris",None,"France")),
      result("treasury","Treasury Department","Treasury employee proposed as representative at Bern","government_assignment","high",A,
             "A March 13, 1942 letter identifies the employment and requests accreditation; formal dates unknown",
             "documented_prewar",
             "A March 13, 1942 Treasury letter lists Charles B. Dyar among its employees and requests accreditation for Bern. Later histories independently place him in OSS work there.",
             "This is the latest documented pre-OSS institution, not a verified transfer order. The proposed diplomatic title does not prove approval, and the literature’s May 1942 arrival is not an OSS appointment date.",
             ("treasury-42",),("treasury-36","dyar-bern","barth"),location=("Bern",None,"Switzerland")),
    ])
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=129)
    for d in bundle["sources"]:
        d["access_date"] = DATE
    custom = {12:"Second Albert Duryee: correction of earlier short-field description; compare distinct first and second original fields.",
              20:"Wilmer Coffman Dutton Jr.; compare Dartmouth upperclass and wartime directories, later letter and OSS biography.",
              34:"Charles B. Dyar; distinguish 1930 namesake, dated Treasury records and independently documented Bern OSS role."}
    for a in bundle["research_attempts"]:
        row = int(a["key"].rsplit("-",1)[1])
        a.update(query_text=f"p. 129/{row}, {cases[row][0]}: "+(HOLDS[row][4] if row in HOLDS else custom[row]),
                 query_variant_type="archival_and_identity_followup",rejection_reasons=cases[row][7])
        if row in PRESS:
            a["last_error_redacted"] = f"{len(PRESS[row])} public newspaper page request(s) inaccessible; not counted as reviewed."
    if len(bundle["research_attempts"]) != 31 or len(bundle["claims"]) != 4:
        raise ValueError("Recheck 30 first inspections, one corrective inspection and four findings.")
    return bundle


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                       args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
