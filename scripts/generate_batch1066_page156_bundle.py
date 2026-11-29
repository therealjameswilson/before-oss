"""The individual page 156 dispositions after the separate Herman Friis review."""
from __future__ import annotations

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as prior_official_sources
from scripts.generate_batch1064_opening_bundle import ROOT, source

OUTPUT = ROOT / "research/evidence-page156-french-froberg-review_batch-1066_2026-11-29.json"
P = "b1066p156-"
A, B, C, D = ("A_direct_official", "B_authoritative_institutional",
              "C_reputable_contemporary_or_scholarly", "D_correlative_or_secondary")
COHORT = """1|aa01f77a-a947-5ea2-bf9b-7740fa04ebeb|Elinor M French
2|bf6fadd8-e84b-5ce7-a4e3-f53f19383911|Gertrude E French
3|3496bc10-baa6-52a8-a40b-9ea75f2133b6|Isabelle French
4|c2f26fec-6bf2-5daf-ace5-b9bb970093af|Marjorie E French
5|e758afa2-44e7-5999-8e53-166d6b213f8c|Stewart French
6|bf036dac-0360-58a6-bce4-5a0ee9dab0b0|William R French
7|024318bf-0bf3-5b61-9f9e-f42acf901cd2|George D French Jr.
8|dc7ecdef-b213-5768-a129-d887f58881aa|John French Jr.
9|8cf25b04-202f-5e8f-a529-52e40e893423|Jacob Frenkel
10|ddb20e7f-fc1a-5ccb-ab07-ac1c5f4c9088|Bernard E Frett Jr.
11|2ed6ac12-a583-5fd9-9609-f3b055fb317a|Alvin G Freudenburg
12|b8adf901-8cac-5132-8d53-9587d116baa1|Louis R Freund
13|4be5f6fd-9b2b-54d4-bca9-dc44fc86403d|Walter L Freund
14|b5093a3a-3e95-5e74-869f-9668b524e378|Walter L Freund
15|7664ff97-2c3f-5dc6-a02b-7263dbceb699|Charles Freund Jr.
16|ea85472a-0065-5053-a074-33aacd88eda0|Howard R Freund Jr.
17|a4dbd3a4-9217-5875-b910-ce25431cd8c6|Milton Freundel
18|b0503853-f67a-5c4d-826a-0720b5dcf173|Hans W Freundenthal
19|a180b768-5ee3-5482-9e6b-754a1f66cd47|Mary H Frew
20|2fd9bc94-98e2-524e-8da2-3c83e6e938dd|John R Frey
21|89847251-f015-5c06-8c00-393b1d1313ea|Hubert J Freyn
22|ff4e97ea-3706-50bd-bbbd-1db1449fdf2a|Frederick C Frick
23|fc3bb4b8-8415-5b27-97fb-462fba514c15|Louise F Frick
24|995df8bd-a20f-5ad5-b38b-e8f33bad362b|Robert W Frick
25|60dda1d5-495a-53ae-83be-3045ba64c37c|Nolen J Frickely
26|6580ba12-6c29-55c8-9b71-239cdd8e3dcd|Miriam E Fricken
27|4c4eb1ab-7708-5310-9f96-e9c98b4d0aeb|Raymond G Fridley
28|2f74b51e-9109-59ce-84ca-37ba8b885295|Bertram Fried
29|16c92cf5-ce1e-59ad-a91c-b3d08789c941|Richard Fried
30|cc61532f-3e27-56dd-a478-380194eda713|Ernst A Friedheim
31|a7986e37-d8f4-526b-be9f-7dc3000e5a6f|Charles B Friediger
32|53f345fa-99aa-591c-a8c8-a7ecead0bf0e|Gertrude W Friedman
33|5ab92dc4-5673-5760-af1b-c8e8d58572e0|Harold L Friedman
34|d29f4ee4-9ba9-5c03-84c1-a7fb4bdefad7|Herbert E Friedman
35|d9dcc938-da98-52b8-aa79-ccc4d56bd7be|Hyman M Friedman
36|2b1b8b43-76f7-5e0d-ba6d-58bb2311b983|Ruthe F Friesinger
38|60364af0-adb9-5e58-a73c-ce8783ec991d|Paul W Frillman
39|30bdb60f-45ce-535d-a439-69ebe293f254|Gladys E Frisch
40|db6426e7-e1e0-596f-acc6-abcb156c3e49|Wanda W Frisch
41|32924b81-941a-59f8-9f61-054c7f1cb5d3|Frank A Frisoli
42|13641036-203b-573d-9b65-af803a5241f8|Richard F Fritch
43|4e442864-811f-58ef-bdd5-a182ad89bd70|Donald M Fritts
44|d10924c2-469c-5b88-91ce-782ba3845439|Cyril L Fritz
45|404d3d32-bb94-5332-960d-a54e389bcc85|Arthur P Frizzell
46|f61f7f62-0154-5234-a4d3-2cf7cd1bb096|Paul Froberg"""
ROWS = {int(row): (pid, name) for row, pid, name in (line.split("|") for line in COHORT.splitlines())}

ARMY = {
    6: ("1942-04-18", "316", "farm hand on a general farm", 172),
    7: ("1942-12-05", "593", "foreman in mineral extraction", 175),
    10: ("1942-09-04", "992", "student", 304),
    14: ("1943-08-12", "002", "actor or actress", 170),
    15: ("1941-02-17", "105", "general office clerk", 171),
    17: ("1943-08-31", "797", "apprentice in other construction or hand trades", 175),
    25: ("1943-02-18", "834", "planing mill occupation, not elsewhere classified", 173),
    27: ("1942-11-02", "497", "electrician", 174),
    31: ("1943-06-08", "006", "author, editor, or reporter", 170),
    33: ("1942-09-18", "992", "student", 304),
    41: ("1941-02-21", "805", "confection production occupation", 173),
    44: ("1941-02-10", "238", "midwives and practical nurses", 172),
}
ABSENT = {21, 43}
DUP_GROUP = "p156-walter-l-freund-b251"
AMBIGUOUS = {2, 3, 8, 9, 12, 13, 18, 20, 22, 24, 28, 29, 30, 34, 39, 40, 42, 43}
NOTES = {
    1: "The neighboring French entries do not supply this Elinor M. row with an earlier job. A differently named city-directory entry is not an identification.",
    2: "Separate the E-initial record from other historical Gertrude French leads; no corroborating OSS link was found.",
    3: "There are same-name engineering and government-service leads. None independently connects to Box 250; hold both the institution and any job.",
    4: "The E-initial search did not identify a dated employer and independent match. Query the full middle name once documented.",
    5: "The office of the U.S. Virgin Islands governor and the wartime Army-to-OSS transfer are documented separately; no specific Army unit is inferred.",
    6: "The Army code names a general-farm work category, not a farm owner or employer.",
    7: "Full code 593 specifies mineral-extraction supervision, not the apprentice code 793. No mine, quarry, oil operation or employer may be inferred.",
    8: "The junior suffix and first-lieutenant grade are clues; there is no independently matched employer from the common name.",
    9: "Same-name leads do not corroborate the indexed rank/identifier context. Wartime and later namesakes remain separate.",
    10: "The Army records student status and no school. A modern obituary is not evidence of where he studied pre-OSS.",
    11: "Seek the earlier Army posting or a commissioning record tied to this specific Captain Freudenburg.",
    12: "The Army hit reads OUIS rather than LOUIS. A plausible dropped letter is not by itself an independent bridge; hold the code and comparison privately.",
    13: "The printed private grade belongs to this row. The adjacent corporal entry has its own matching Army identifier; this row receives none of that evidence.",
    14: "The corporal row alone receives the Army code. A year of stage or screen work, a theater and a production company are not inferred.",
    15: "Preserve the junior suffix. The 1941 Army entry corroborates only the civilian clerk category.",
    16: "The middle initial and junior suffix do not supply a verified pre-OSS institutional relationship; do not draw one from other Freund entries.",
    17: "The Army classification names a group of apprenticeships, not a specific trade or employer.",
    18: "Keep the printed Freundenthal spelling; a Freudenthal discovery variant is not automatically a correction or the same person.",
    19: "Seek an independently corroborated middle name and locality before attaching a Mary Frew employment record.",
    20: "Require at least two independent corroborating identifiers before attaching any employment to this common name.",
    21: "A contemporary exchange notice and letter establish attendance. The China News Service finding aid and official postwar statement place other portions of the distinctive-name chronology. The Army identifier returned no hit in this file.",
    22: "Do not attach educational or professional records for any Frederick Frick without a second identifier.",
    23: "No independently linked and dated pre-OSS employer for this F-initial entry; do not use family or postwar lead material.",
    24: "No match between the indexed military context and any exact-name civilian record; ask for a dated assignment from the file.",
    25: "The Army name differs in both spelling components. The National Park Service independently identifies the same middle initial and very specific technician fifth grade under Nolan J. Frickey, in OSS. Keep both spellings.",
    26: "Retain the terminal n in Fricken; neighboring Frick names are distinct unless an independent source says otherwise.",
    27: "The Army record supplies electrician as a civilian category, not a named employer or military posting.",
    28: "No stable match to a dated employer for this entry without a middle initial; do not conflate Bertram and Richard.",
    29: "Several same-name leads lack a Box 251 bridge; request complete identifiers and service dates before attachment.",
    30: "Wartime named inventor documents suggest a same-name scientist. They are not by themselves an employment record or a match to the Box 252 person.",
    31: "Army spells the surname PRIEDIGER. Sources citing the original OSS records corroborate Charles B. Friediger, and the nonshared identifier agrees. The dated code is an occupational group, not a newspaper employer.",
    32: "No independent source joined W-initial civilian records to the original Box 252 subject.",
    33: "The Army entry supports student status but no school, term of attendance or qualification.",
    34: "The E-initial row must not inherit another Friedman's service or civilian history.",
    35: "Keep the M initial when comparing civil documents; no reliably matched prewar workplace established.",
    36: "The final e in Ruthe is printed. Other Friesinger family material does not document this person's employer.",
    38: "The original catalog and oral history identify an early American Volunteer Group chaplaincy. The range in the general finding aid is not treated as proof of service in an unchanged unit through 1945.",
    39: "No stable early chronology was found for the E-initial profile. The adjacent Wanda W entry is separate.",
    40: "Seek an independent linked identifier and dated records of earlier employment; the neighboring Gladys E row is separate.",
    41: "The code is confection production, not a confirmed confections firm. A younger local namesake and later directories do not identify an earlier employer.",
    42: "The exact F-initial spelling is insufficient to attach a same-name obituary or a differently spelled Fritz identity.",
    43: "The eligible Army identifier produced no exact match. Retain Fritts separately from Fritch and Fritz.",
    44: "The historical occupational grouping does not distinguish midwifery from practical nursing and names no employer. Do not infer a specific license or duty.",
    45: "Port Huron directory employment comes before the documented 1943 Army enlistment; the last date with Meacham is unknown.",
    46: "The Texas A&M newspaper identifies student status before wartime volunteering. The memorial and hometown newspaper match the identity; the school is not an employer.",
}


def ref(key, locator=None, context=False):
    return dict(source_key=P + key, locator_override=locator, support_type="context_only" if context else "supports")


def sources():
    official = [dict(old, key=P + key, locator=loc) for old, key, loc in
                zip(prior_official_sources(), ("index", "army", "tech", "codes"), (
                    "PDF p. 156, rows 1–46; names visually checked",
                    "ASNEF.FIN.DAT; exact private identifier and individually reviewed spelling variants",
                    "Physical pp. 44–46; name, entry date and occupation columns",
                    "Physical pp. 170–175 and 304; Code No. 30",
                ), strict=True)]
    official[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 250–253",
                       rights_notes="Protected identifiers withheld.")
    other = [
        ("french-obit", "https://www.washingtonpost.com/archive/local/1992/10/30/senate-aide-stewart-french-dies-at-87/80a5484d-6ec3-419e-807d-bc80c75deefb/",
         "Senate Aide Stewart French Dies at 87", None, "The Washington Post", "1992-10-30",
         "Biographical chronology of reporting work, federal and island service, and Army-to-OSS transfer", C),
        ("french-news", "https://ufdcimages.uflib.ufl.edu/AA/00/09/74/26/00198/1942062201.pdf",
         "Puerto Rico World Journal, June 22, 1942", None, "Puerto Rico World Journal; University of Florida Digital Collections",
         "1942-06-22", "Printed p. 3; St. Thomas report names Stewart French, Executive Assistant to the Governor", C),
        ("french-cia", "https://www.cia.gov/readingroom/docs/CIA%20AND%20NAZI%20WAR%20CRIM.%20AND%20COL.%20CHAP.%201-10%2C%20DRAFT%20WORKING%20PAPER_0005.pdf",
         "CIA and Nazi War Criminals and Collaborators, draft working paper, chapter four", "CIA History Staff",
         "Central Intelligence Agency, FOIA Reading Room", None, "Chapter 4 endnote citing a named 1945 RG 226 document; identity context only", A),
        ("freyn-school", "https://divinity-adhoc.library.yale.edu/UnitedBoard/Yenching_University/Box%20373/RG011-373-5703.pdf",
         "The Yenching News, no. 65", None, "Yenching University; Yale Divinity Library, United Board archives",
         "1935-03-23", "Vol. 1 no. 65, front page, Yenching-Columbia Exchanges Approved", B),
        ("freyn-timperley", "https://adhoc.yalepages.org/Media/PDFs/Nanking/NMP0095.pdf",
         "Letter from H. J. Timperley to Miner Searle Bates", "H. J. Timperley",
         "Yale Divinity Library, Nanking Massacre Project", "1938-02-04",
         "Printed page 2, describes Hubert Freyn as a former exchange student at Yenching", A),
        ("freyn-china", "https://findingaids.library.columbia.edu/pdf/cul-4079544.pdf",
         "Indusco Inc. records, 4079544", None, "Columbia University Libraries, Rare Book & Manuscript Library", None,
         "Series II, subseries II.1, Hubert Freyn (New York, China News Service), 1942", B),
        ("freyn-editor", "https://resolve.cambridge.org/core/services/aop-cambridge-core/content/view/3672B5E4B3A96FAF2EA2A23EF4BBB03C/S0021911800125562a.pdf/notes_and_news.pdf",
         "Notes and News", None, "The Far Eastern Quarterly; Cambridge University Press", None,
         "Information on Far Eastern Studies, Hubert Freyn; describes former editorship", C),
        ("freyn-investigation", "https://upload.wikimedia.org/wikipedia/commons/6/65/NDL12921809_Pros._Doc._No._1893-_Statement_of_Hubert_J._FREYN_concerning_Japanese_Narcotics_Traffic_in_China._14_May_1946.pdf",
         "Prosecution Document No. 1893: statement of Hubert J. Freyn, May 14, 1946", "International Prosecution Section; Hubert J. Freyn",
         "International Military Tribunal for the Far East; National Diet Library scan mirrored at Wikimedia Commons",
         "1946-05-14", "Analysis sheets, exact name and chronology; not evidence of OSS start", A),
        ("freyn-book", "https://www.dl-library.net.cn/book/718/Prelude-to-war-717028.html",
         "Prelude to War: the Chinese Student Rebellion of 1935–1936", "Hubert Freyn",
         "Dalian Library, catalog of special holdings", "1939", "Catalog entry; names the China Journal Publishing Company as the book publisher", B),
        ("frickey", "https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
         "OSS in Action: The Mediterranean and European Theaters", "John Whiteclay Chambers II",
         "National Park Service", None, "Account naming Technician Fifth Grade Nolan J. Frickey of New Orleans; identity only", B),
        ("friediger-oss", "https://epa.oszk.hu/01200/01268/00038/pdf/EPA01268_betekinto_2016_2_3.pdf",
         "The OSS and Hungary, 1942–1945 (Hungarian article)", "Duncan Bare", "Betekintő; Hungarian Electronic Periodicals Archive",
         "2016", "Passage naming Friediger on the Austrian OSS mission; citation to NARA RG 226 E 509 WN 19051", C),
        ("friediger-austria", "https://klahrgesellschaft.at/Mitteilungen/Loidl_1_06.html",
         "Wartime American intelligence and Austrian exile organizations", "Simon Loidl",
         "Mitteilungen der Alfred Klahr Gesellschaft", "2006", "Notes on Charles B. Friediger and citations to wartime OSS reports", C),
        ("frillman-papers", "https://digitalcollections.hoover.org/objects/61618/paul-frillmann-papers",
         "Paul Frillmann papers", None, "Hoover Institution Library & Archives", None,
         "Collection summary; American missionary in China and American Volunteer Group chaplaincy", B),
        ("frillman-mission", "https://www.aoi.uzh.ch/dam/jcr%3A4e9ab4ce-cf08-4b7f-9258-c57c567ec3db/History%2520China%2520America%2520United%2520States%2520of%2520Names.pdf",
         "History China and United States of America: Names", None, "University of Zurich, Institute of Asian and Oriental Studies",
         None, "Alphabetical entry for Frillmann, Paul W.; gives mission organization, Hankou, and years", D),
        ("frillman-memo", "https://digitalcollections.hoover.org/objects/61621/paul-w-frillman-memo-to-chief-si-oss-ct-regarding-third",
         "Paul W. Frillman memo to Chief, SI, OSS, CT regarding Third War Area activities", "Paul W. Frillman",
         "Hoover Institution Library & Archives", "1945-05-12", "Item title and creator metadata only; text restricted to the reading room", B),
        ("frillman-hanks", "https://wildcard.michiganservicehub.org/records/emma-jane-red-petach-hanks-interview-video-and-transcript-4-8-1991",
         "Emma Jane “Red” Petach Hanks interview (video and transcript, 4 of 8)", "Emma Jane Hanks; interviewed by Frank Boring",
         "Michigan Memories", "1991", "Item description records Hanks identifying the AVG chaplain in Kunming in February 1942", B),
        ("frillman-news", "https://cdn.manchesterhistory.org/News/Manchester%20Evening%20Hearld_1942-07-16.pdf",
         "Manchester Evening Herald, July 16, 1942", None, "Manchester Evening Herald; Manchester Historical Society",
         "1942-07-16", "Article naming Paul Frillman in the American Volunteer Group; civilian title and later dates not inferred", C),
        ("frizzell-dir", "https://stclaircountylibrary.org/content/download/3401/41491/version/1/file/PortHuronCityDirectory1940-1941_Part2Compressed.pdf",
         "Port Huron City Directory, 1940–1941, Part 2", None, "St. Clair County Library System",
         "1940–1941", "Alphabetical entries under Frizzell, Arthur P. and Meacham, Frank N., Co.", C),
        ("frizzell-obit", "https://www.dignitymemorial.com/obituaries/temple-terrace-fl/arthur-frizzell-6274680",
         "Arthur Pentz Frizzell obituary", None, "Dignity Memorial; Blount & Curry Funeral Home", "2015",
         "Biographical paragraphs, Port Huron, 1943 Army enlistment and subsequent OSS selection", D),
        ("frizzell-cia", "https://www.cia.gov/resources/csi/static/Louis-Ojibway.pdf",
         "Remembering Louis Austin O’Jibway", None, "Studies in Intelligence; Central Intelligence Agency",
         "2020-06", "Names Arthur P. Frizzell in wartime OSS service; identity only", B),
        ("froberg-aggie", "https://newspaper.library.tamu.edu/lccn/sn84009780/1945-08-01/ed-1/seq-2/",
         "The Texas Aggie, August 1, 1945", None, "Association of Former Students; Texas A&M University Libraries",
         "1945-08-01", "Image 2, Sgt. Paul Froberg ’45; identifies him as a junior when he volunteered in 1943", C),
        ("froberg-alvin", "https://texashistory.unt.edu/ark:/67531/metapth1252073/m1/1/",
         "The Alvin Sun, January 10, 1946", None, "The Alvin Sun; The Portal to Texas History",
         "1946-01-10", "Page 1, Paul Froberg; identifies his wartime service in Burma", C),
        ("froberg-mem", "https://www.ossreborn.com/files/OSS_Sum10_Final.pdf",
         "OSS Detachment 101 memorial plaque", None, "The OSS Society Journal", "2010 (Summer/Fall)",
         "News section, image naming SGT Paul Froberg among the Detachment 101 personnel commemorated", B),
    ]
    return official + [dict(source(P + row[0], *row[1:]),
                            access_date="2026-11-29" if row[0] in {"freyn-timperley", "frillman-mission"} else "2026-11-28")
                       for row in other]


def organization(key, name, kind, sector, **fields):
    return dict(key=key, canonical_name=name, organization_type=kind, sector=sector, **fields)


ORGS = [
    organization("usvi", "Office of the Governor of the United States Virgin Islands", "territorial executive office", "state_or_local_government",
                 historical_name="Office of the Governor of the Virgin Islands", country="United States",
                 normalization_notes="The U.S. Virgin Islands office is not Puerto Rico's governorship. The San Juan newspaper reports on St. Thomas."),
    organization("army-service", "United States Army", "military service", "military",
                 organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4", historical_name="U.S. Army",
                 aliases=["Army", "Army Airborne"], country="United States", active_dates="1775-present",
                 normalization_notes="Existing primary Army organization reused; Army Airborne and paratrooper wording remains on the individual affiliations."),
    organization("us-attorney", "United States Attorney's Office in New York (district not established)", "federal prosecutorial office", "federal_government",
                 historical_name="U.S. Attorney's Office", country="United States",
                 normalization_notes="Distinguish city/state wording from the federal judicial district. The biography does not identify a district."),
    organization("monitor", "The Christian Science Monitor", "newspaper", "journalism_and_media", country="United States",
                 historical_name="Christian Science Monitor"),
    organization("world", "New York World-Telegram", "newspaper", "journalism_and_media",
                 organization_id="5b763793-9f40-5459-a8cb-0d382caf174a", historical_name="New York World-Telegram",
                 aliases=["World-Telegram", "World-Telly"], city="New York", state_or_region="New York",
                 country="United States", active_dates="1931-1966",
                 normalization_notes="The contemporary newspaper uses the informal form World-Telly; the canonical historical newspaper name is retained separately."),
    organization("ap", "Associated Press", "news agency", "journalism_and_media",
                 organization_id="1cce547e-7a64-51d8-a283-fe048078dc74", historical_name="Associated Press",
                 aliases=["AP"], country="United States",
                 normalization_notes="The historical name is preserved. James Crayhon's photo-desk role is an employment affiliation, but the evidence does not prove it was his final civilian employer or immediate predecessor to OSS service."),
    organization("meacham", "Frank N. Meacham Co.", "wholesale distributor", "business_and_industry",
                 historical_name="Frank N. Meacham Co.", aliases=["F. N. Meacham Co."],
                 city="Port Huron", state_or_region="Michigan", country="United States",
                 normalization_notes="The directory associates Frizzell with the wholesaler, not with a named product line or occupation."),
    organization("aam", "Agricultural and Mechanical College of Texas", "college", "academia_and_research",
                 historical_name="Agricultural and Mechanical College of Texas", aliases=["Texas A&M", "A. & M."],
                 city="College Station", state_or_region="Texas", country="United States",
                 normalization_notes="The modern Texas A&M name is only a discovery alias. Student status is not employment."),
    organization("yenching", "Yenching University", "university", "academia_and_research",
                 historical_name="Yenching University", city="Peiping", country="China",
                 normalization_notes="Student exchange is not a university staff appointment."),
    organization("cns", "China News Service (wartime New York office)", "news service", "journalism_and_media",
                 historical_name="China News Service", city="New York", state_or_region="New York", country="United States",
                 normalization_notes="New York office as identified in the 1942 finding-aid entry; no merger with the San Francisco entry or a later namesake without documented administrative linkage."),
    organization("chinaj", "The China Journal", "periodical", "journalism_and_media", historical_name="The China Journal",
                 city="Shanghai", country="China", normalization_notes="The editorship of the periodical is distinct from authorship of a book issued by the associated publisher."),
    organization("avg", "American Volunteer Group", "volunteer military aviation group", "military",
                 organization_id="d365a4ed-464e-58a7-af87-89d30948baa5",
                 historical_name="American Volunteer Group of the Chinese Air Force",
                 aliases=["Flying Tigers", "American Volunteer Group of the Chinese Air Force"], country="China",
                 normalization_notes="The historical organizational name and the familiar Flying Tigers alias are both preserved."),
    organization("lutheran-mission", "Evangelical Lutheran Mission (Hankou)", "Christian mission",
                 "labor_nonprofit_and_religion", historical_name="Evangelical Lutheran Mission",
                 city="Hankou", country="China",
                 normalization_notes="The documented mission assignment is not automatically paid employment or a separate modern denomination."),
]

FRENCH = "The exact distinctive name appears in Box 250, the dated newspaper report, and the later obituary that explicitly connects his federal and island work to Army service and OSS. A CIA history citing 1945 OSS records corroborates the wartime identity."
FRIZZELL = "The matching unusual name and middle initial occur in the Port Huron directory and Box 253. The obituary gives the full middle name, explicitly places his upbringing in Port Huron, and connects his Army career to OSS; the CIA history independently names his wartime OSS role."
FREYN = "The exceptional full name and middle initial agree across the OSS index, Yale's contemporary Yenching record, and the International Prosecution Section's 1946 source identification. The Columbia finding aid and journal account place the same name in dated China-focused work."
FRILLMAN = "Hoover indexes a dated wartime OSS memo under the exact name and preserves the collection creator's double-n spelling. The collection's earlier chaplaincy is independently identified in Hanks's account."
FROBERG = "Two contemporary newspapers identify the exact name, rank and Burma service. The memorial identifies the same sergeant with OSS Detachment 101, matching the index rank; the Texas A&M paper identifies his pre-service school."
FRICKEY = "The Army name and the NPS account agree under Nolan J. Frickey. The matching nonshared private identifier and independent, exact OSS grade of technician fifth grade bridge it to printed Nolen J Frickely. No printed field is overwritten."
FRIEDIGER = "The nonshared private identifier and given name plus middle initial agree. Independent archival historians cite the unusual exact indexed Friediger name in wartime OSS records, corroborating the intended surname despite the Army record's initial P."


def add(affs, claims, row, *, key, role, rel, start, end, precision, timing, match, statement, paraphrase,
        refs, conf="high", quality=B, org=None, raw=None, occupation=None, basis="documented_prewar",
        immediate=False, civilian=False, country=None, city=None):
    pid, _ = ROWS[row]
    key = f"{P}row{row}-{key}"
    publication = "published" if conf in {"high", "confirmed"} else "publish_qualified"
    affs.append(dict(key=key, person_id=pid, organization_key=org, organization_name_as_found=raw,
                     relationship_type=rel, role_title=role, occupation=occupation, start_date=start, end_date=end,
                     date_precision=precision, country=country, city=city, immediate_pre_oss=immediate,
                     last_civilian_pre_service=civilian, pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
                     claim_confidence=conf, source_quality=quality, publication_status=publication, research_notes=timing))
    claim_type = ("immediate_pre_oss_affiliation" if immediate else "last_civilian_pre_service" if civilian else
                  "occupation" if org is None and rel != "student" else "other_pre_oss_affiliation")
    claims.append(dict(key=key, person_id=pid, affiliation_key=key, claim_type=claim_type, claim_text=statement,
                       evidence_paraphrase=paraphrase, identity_match_assessment=match, temporal_assessment=timing,
                       match_notes=match, claim_confidence=conf, source_quality=quality, publication_status=publication,
                       sources=refs))


def special(affs, claims, row, index, match):
    def named(key, role, rel, start, end, precision, timing, statement, paraphrase, cited,
              *, raw=None, basis="documented_prewar", immediate=False, civilian=False, conf="high", quality=C,
              city=None, country=None):
        add(affs, claims, row, key=key, org=key, raw=raw, role=role, rel=rel, start=start, end=end,
            precision=precision, timing=timing, match=match, statement=statement, paraphrase=paraphrase,
            refs=[index] + [ref(s, context=context) for s, context in cited], quality=quality, conf=conf,
            basis=basis, immediate=immediate, civilian=civilian, city=city, country=country)

    if row == 5:
        biog = [("french-obit", False), ("french-cia", True)]
        for key, name, role, city, country in (
            ("monitor", "Christian Science Monitor", "reporter", None, None),
            ("world", "New York World Telegram", "reporter", None, None),
            ("ap", "Associated Press", "correspondent in Rome", "Rome", "Italy"),
        ):
            named(key, role, "employment", None, None, "1930s only; no exact dates",
                  "The obituary places the employment in the 1930s without giving individual start and exit dates or the order of the three reporting jobs.",
                  f"Stewart French worked as a {role} for the {name} during the 1930s.",
                  f"The obituary identifies French's earlier work as {role} for {name}.", biog,
                  raw=name, city=city, country=country)
        named("us-attorney", "assistant U.S. attorney", "employment", "1940", "1941", "Years reported; district and exact dates unknown",
              "The biography places the federal post before the territorial position. It does not say which New York district employed him.",
              "Stewart French was an assistant U.S. attorney in New York in 1940 and 1941.",
              "The obituary lists the federal position after journalism and before legal work in the Virgin Islands.", biog,
              raw="assistant U.S. attorney in New York", country="United States")
        named("usvi", "legal adviser and executive assistant to the governor", "employment", "1941", "1943",
              "Years from the obituary, plus a June 1942 contemporary observation",
              "The obituary sequences his territorial job directly before Army entry. The exact end date is not stated.",
              "Stewart French served the governor of the U.S. Virgin Islands as his last documented civilian employer before military service.",
              "The obituary names his work as legal adviser from 1941 to 1943. A contemporary newspaper names him as the governor's executive assistant in June 1942.",
              [("french-obit", False), ("french-news", False), ("french-cia", True)],
              raw="governor of the U.S. Virgin Islands", basis="explicit_immediate", civilian=True)
        named("army-service", "United States Army service; unit not identified", "military_assignment", None, None,
              "After the territorial job and before OSS; individual transfer date unverified",
              "The obituary explicitly identifies Army service followed by transfer to OSS; the sources do not name a unit.",
              "Stewart French transferred to OSS from the U.S. Army.",
              "The obituary describes Army entry and then transfer to OSS.", biog, raw="Army",
              basis="explicit_immediate", immediate=True)
    elif row == 21:
        named("yenching", "graduate exchange student", "student", None, None,
              "Approved March 1935 and described as a former exchange student by February 1938",
              "The two contemporary sources bracket the exchange without giving exact attendance dates or establishing employment.",
              "Hubert Joseph Freyn was a graduate exchange student at Yenching University before the war.",
              "The university newspaper named him among approved exchange students in 1935; Timperley's 1938 letter describes him as a former Yenching exchange student.",
              [("freyn-school", False), ("freyn-timperley", False), ("freyn-investigation", True)],
              raw="Yenching University", quality=B, city="Peiping", country="China")
        named("chinaj", "editor", "employment", None, None,
              "Former editorship retrospectively documented; exact term unknown",
              "A professional journal attests his former editorship, and a contemporary book connects him to the publisher; the exact end date and OSS sequence are not known.",
              "Hubert Freyn is identified as a former editor of The China Journal.",
              "The journal's news column identifies the former editor; the catalog corroborates Freyn's historical relationship with the periodical's publisher.",
              [("freyn-editor", False), ("freyn-book", True), ("freyn-investigation", True)],
              raw="The China journal", basis="temporal_relation_uncertain", conf="medium", country="China")
        named("cns", "named correspondent in an archival finding aid", "professional_affiliation", "1942", "1942",
              "Year of the archived correspondence; no employment term inferred",
              "The finding aid connects Freyn to the wartime service but does not say if he was employed or document its sequence relative to OSS.",
              "A 1942 correspondence folder identifies Hubert Freyn with the China News Service in New York.",
              "The folder label supplies name, place, organization and year, but no title or pay relationship.",
              [("freyn-china", False), ("freyn-investigation", True)], raw="China News Service",
              basis="temporal_relation_uncertain", quality=B, conf="medium", city="New York", country="United States")
    elif row == 38:
        named("avg", "chaplain", "military_assignment", "1942-02", None,
              "February 1942 witness observation; exact tenure not asserted",
              "The February 1942 observation predates formal OSS. The precise date of his subsequent moves and any intermediate postings remain unverified.",
              "Paul W. Frillman was chaplain to the American Volunteer Group in China in early 1942.",
              "Hanks's oral history identifies him as the chaplain in Kunming in February 1942, corroborating the finding aid.",
              [("frillman-hanks", False), ("frillman-papers", False), ("frillman-news", True), ("frillman-memo", True)],
              raw="American Volunteer Group", quality=B, city="Kunming", country="China")
        named("lutheran-mission", "missionary", "professional_affiliation", "1936", "1941",
              "Years reported in the collection biography; exact term and compensation unverified",
              "The cited institutional chronology agrees with Hoover's years. A contemporary appointment document and compensation details have not been verified.",
              "A biographical register identifies Paul Frillman with the Evangelical Lutheran Mission at Hankou before his aviation chaplaincy.",
              "The Zurich register names the mission and location, while the Hoover finding aid corroborates his China missionary service from 1936 to 1941.",
              [("frillman-mission", False), ("frillman-papers", False), ("frillman-memo", True)],
              raw="Evangelical Lutheran Mission", quality=D, conf="medium", city="Hankou", country="China")
    elif row == 45:
        named("meacham", "employee; specific role not stated", "employment", None, None,
              "1940–1941 directory observation only",
              "The directory documents earlier civilian work. A later biography records Army entry in 1943, leaving a gap that prevents declaring this the last civilian employer.",
              "The 1940–1941 Port Huron directory lists Arthur P. Frizzell as employed by F. N. Meacham Co.",
              "The alphabetical directory entry names him and his employer. The company listing confirms it was a wholesaler; it does not name Frizzell's job.",
              [("frizzell-dir", False), ("frizzell-obit", True), ("frizzell-cia", True)],
              raw="F N Meacham Co", city="Port Huron", country="United States")
        named("army-service", "U.S. Army infantry officer", "military_assignment", "1943", None,
              "Enlistment year; commissioning and selection dates not specified",
              "The obituary explicitly sequences Army infantry commissioning and selection for OSS. It does not identify a regiment.",
              "Arthur P. Frizzell was an Army infantry officer before being selected for OSS training.",
              "The obituary states he entered the Army in 1943, was commissioned in the infantry, and then was selected for OSS training.",
              [("frizzell-obit", False), ("frizzell-cia", True)], raw="U.S. Army",
              basis="explicit_immediate", immediate=True, quality=D)
    elif row == 46:
        named("aam", "undergraduate student", "student", "1943", None,
              "Reported junior-year status; graduation not established",
              "His junior year is specifically placed before wartime volunteering. Class of 1945 is not proof of graduation or college employment.",
              "Paul Froberg was a junior at the Agricultural and Mechanical College of Texas when he volunteered for wartime service in 1943.",
              "The college paper's 1945 notice explicitly places Froberg in his junior year before wartime volunteering.",
              [("froberg-aggie", False), ("froberg-alvin", True), ("froberg-mem", True)],
              raw="A. & M.", basis="strongly_date_bounded", city="College Station", country="United States")


def build_bundle():
    affs, claims, updates, attempts = [], [], [], []
    special_rows = {
        5: (FRENCH, "verified_employer_found", None, 4),
        21: (FREYN, "needs_temporal_review", ["Hubert Joseph Freyn"], 8),
        38: (FRILLMAN, "requires_archival_review", ["Paul W. Frillmann", "Paul Frillmann"], 6),
        45: (FRIZZELL, "verified_employer_found", ["Arthur Pentz Frizzell"], 4),
        46: (FROBERG, "requires_archival_review", None, 4),
    }
    for row, (pid, name) in ROWS.items():
        box = 250 if row in {1, 2, 3, 4, 5, 7, 8} else 251 if row < 32 and row != 30 else 252 if row < 41 else 253
        index = ref("index", f"PDF p. 156, row {row}, Box {box}; protected identifier withheld", True)
        identity, match, aliases, count = ("ambiguous" if row in AMBIGUOUS else None), None, None, 1
        status = "needs_identity_review" if identity else "requires_archival_review"
        rejection = None
        if row in ABSENT:
            count += 1
        if row == 12:
            count += 1
            rejection = "The bulk hit appears to omit the leading letter in the given name; no independently dated military or civil record confirms the variant for this index row."
        if row in ARMY:
            date, code, category, page = ARMY[row]
            student = code == "992"
            identity = "high_confidence"
            status = "requires_archival_review" if student else "occupation_only_found"
            match = "Official Army entry with agreeing name and nonshared protected identifier."
            refs = [index, ref("army", f"Army entry dated {date}; protected identifier withheld"),
                    ref("tech", context=True), ref("codes", f"Code No. 30, physical p. {page}, code {code}")]
            if row == 25:
                match, aliases = FRICKEY, ["Nolan J. Frickey", "Nolan Frickey"]
                refs.append(ref("frickey", context=True))
            if row == 31:
                match = FRIEDIGER
                refs += [ref("friediger-oss", context=True), ref("friediger-austria", context=True)]
            count = len(refs)
            add(affs, claims, row, key="army", role=category, rel="student" if student else "unknown",
                occupation=None if student else category, start=date, end=date,
                precision="Army-entry observation only",
                timing="The date identifies the entry observation, not when the activity began or ended. The interval to OSS service has not been established.",
                match=match, statement=f"The Army entry dated {date} gives the civilian category {category}. It names no {'school' if student else 'employer'}.",
                paraphrase=f"The Army entry gives code {code}; the visually checked codebook identifies the category as {category}.",
                refs=refs, conf="medium", quality=A, basis="temporal_relation_uncertain")
        if row in special_rows:
            match, status, aliases, count = special_rows[row]
            identity = "high_confidence"
            special(affs, claims, row, index, match)
        priority = "critical" if row in AMBIGUOUS or row in {13, 14} else "high"
        action = f"Examine Box {box} for identification and the precise earlier employer, school or unit. {NOTES[row]}"
        variants = {12: " Army comparison with missing initial letter", 13: " compare private-grade file without borrowing the corporal's identifier",
                    14: " compare corporal-grade file independently", 21: " Hubert Joseph Freyn; China Journal and China News Service",
                    25: " Nolan J. Frickey, official OSS history", 31: " Charles B. Friediger and Army transcription; NARA-cited Austrian mission",
                    38: " Paul W. Frillmann, Hoover and AVG chaplaincy", 45: " Arthur Pentz Frizzell, Port Huron directory",
                    46: " Paul Froberg, Texas A&M and the Alvin Sun"}.get(row, "")
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, name_variants=aliases,
                            research_status=status, manual_review_required=identity != "high_confidence" or row == 14,
                            possible_duplicate_group=DUP_GROUP if row in {13, 14} else None,
                            archival_review_priority=priority, next_action=action))
        attempts.append(dict(key=f"{P}row{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'PDF p. 156 row {row}, Box {box}: "{name}" combined with OSS, wartime, occupation or directory; NARA/CIA/Library of Congress domains; individual source review.{variants}',
                             query_variant_type="page_cohort_exact_official_and_occupation_discovery",
                             started_at="2026-11-28T23:53:00-05:00", completed_at="2026-11-29T00:03:00-05:00",
                             outcome="source_reviewed", sources_reviewed=count, candidate_sources_rejected=int(rejection is not None),
                             rejection_reasons=rejection,
                             research_notes=NOTES[row] + " Search hits alone are not claims. No authenticated Catalog API was used.",
                             next_action=action, attempt_number=1, research_agent_version="before-oss-b1066-page156-v1"))
    return dict(bundle_version="batch-1066-page156-v1", reviewer="Before OSS page 156 records review",
                sources=sources(), organizations=ORGS, affiliations=affs, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
