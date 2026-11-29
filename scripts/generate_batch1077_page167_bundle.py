"""Produce the 45 new, bounded page 167 reviews from inspected evidence."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source

P = "b1077-p167-"
C = "C_reputable_contemporary_or_scholarly"
DATE = "2026-11-29"
OUTPUT = ROOT / "research/evidence-page167-gevers-gibbs-review_batch-1077_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1077.csv"
DATA = """1|8b956526-d021-5273-ac5e-06b08ea83a12|Maxmilian E Gevers|269|D|A 1962 trade profile dates Max E. Gevers's Bankers Trust employment to 1932. A 1946 notice uses Maximilian E. and a Justice Department register uses Maxmilian Edward. The uncommon name and initial make the bank career a probable match, but the institutional records do not separately identify his OSS filing.
2|567f55f4-f092-50b5-8aa8-7f0faff34ab0|Louis Gevinson|269|O|The index and Army entry agree on name and protected field; the 1944 Army category is accountant or auditor. Same-name District of Columbia boxing and Guard records need individual corroboration; the civil-service list ends in 1930 and cannot establish the same person's employer.
3|0082d76a-2a49-5a7b-8369-1af85a34601d|Clariisse D Gevrey|269|I|The original doubled i and D initial are retained. French results for Clarisse in localities named Gevrey are not name matches; the checked resistance and wartime name variants did not connect an occupation or record to this filing.
4|8f6d2e9a-536a-55fa-b1a0-dba45e544708|Alexander G Gewlas|269|O|The Army record categorizes a driver or chauffeur; the Greek operational-group roster names him during OSS. A younger namesake's obituary is not his, and the type of vehicle, employer and earlier unit are not named.
5|5bab20c3-533d-5829-8dfc-0a37e16df0ce|George M Geyer|269|O|The nonshared Army match records machinist at Army entry. Other George Geyer results do not resolve his employer, machine type or an intervening assignment.
6|21310c35-bdd0-5f9f-97c7-88073f803d72|George E Ghecas|269|A|The October 1944 OSS report gives George Ghecas and master-sergeant rank. A 1940 periodical uses George Checas for Danbury High's varsity player; the Danbury memorial uses George E. Ghecas. The separate Lou Ghecas athlete and postwar golf appointment are not assigned.
7|b0c2d6d3-870c-59c1-8edb-9b08986873c5|Peter A Gherardini|269|I|The A initial and surname were checked against war-era and occupational leads. Cemetery and general surname results lacked an independent bridge to Box 269.
8|fb821e39-5e10-52fc-a7b1-4094bbaff62e|Bruno N Ghinazzi|269|I|The full name, N initial and Italian surname were retained. Later cemetery and namesake material did not identify a wartime filing or a dated earlier employer.
9|4d46e706-1be3-53b9-bc0f-f55d4697de2c|George D Ghizoni|269|I|A same-name Army burial lead does not independently establish the D initial, lieutenant grade and OSS connection. No earlier unit or career is assigned.
10|2fe59b12-8385-5548-8640-27dd960449f8|Francis J Giaimo|270|O|The Army entry supports work building transportation equipment other than automobiles and aircraft. Later same-name listings lack a civil employer cross-reference; no plant or manufacturer is inferred.
11|838bf5a8-7cd8-5893-9205-c5be60298375|Anthony Giambalvo|270|I|Several Anthony Giambalvo obituaries give differing middle names and timelines. None has sufficient corroboration to attach a civilian role to this uninitialed entry.
12|c60d6834-4265-5d2e-956d-4b60c0c2959c|Gust N Giamos|270|A|The Army identity link agrees, but the Army category is 000. Visual review of both relevant codebook listings confirms architects are 003, not 000. Do not infer an occupation or unemployment.
13|02b86fb7-e8ec-5a86-877f-c3cededadee2|Frank E Giampa|270|O|The 1942 Army record gives a packing, filling, labeling, marking, bottling or related category. It does not tell which task, company or industry.
14|675f320e-6286-50de-8e7f-5e1e682f4964|Joseph L Giampaolo|270|O|The Army record identifies a warehousing or related materials-handling category. Neither the warehouse nor the employer is named.
15|7169882a-2977-5539-8ab9-39e069ae2b06|Emilio J Gian|270|A|The September 1944 Millville Army Air Field newspaper names Lieutenant Emilio Gian in the installation's Intelligence Section. It gives no initial, protected identity crosswalk or timing relative to OSS. The Millville assignment is kept as a wartime identity lead only.
16|342eda8d-79b9-5ced-a596-206b4404be6b|Harry Gianakon|270|O|The private Army field agrees but the given name is damaged. An obituary independently gives Harry George Gianakon and wartime Army participation. The Army entry records student, not a school or employer. The medical degree dates to 1948 and is not an earlier role.
17|505c890b-50e4-5bb4-9a09-730dea662b64|Anthony Giananni|270|I|The nonshared Army field returns Anthony Giannini, not the printed Giananni. Searches did not establish an official name crosswalk; do not assign the Army category through the unresolved variation.
18|191e58b9-a09b-591e-a0a7-1799a417572b|Angelo Gianaras|270|I|Alec Gianaras and similarly spelled Greek surnames are not corroborated aliases. The searched results do not date a prior employer or unit for Angelo.
19|492bb720-8348-5df5-a9ab-4a74825638da|Joseph D Giandomenico|270|A|The Army name and field agree but 999 is not a usable occupation. Similar surname obituaries do not confirm a named pre-service employer or prove unemployment.
20|f42e99e0-f38b-53c8-ba8f-5c0c5eb7ded2|Sebastian Gianfriddo|270|O|The Army code supports carpenter as a dated category only. Multiple later geographic namesakes and family notices cannot identify his construction employer.
21|92c3d55e-4b94-5432-8c18-f579220fc70f|Domenick J Giangiacomo|270|I|Dominick/Domenick and separated-surname variants yielded no direct confirmation of an earlier job for the J-initial Box 270 entry.
22|511e25c8-066e-5127-ae5b-5e305c102850|Salvatore Giangiulio|270|O|The 1942 Army category is apprentice to a printing trade; no shop or specific trade is identified. Italian archival and American same-name family leads are not transferred to this row.
23|8e760a25-a869-5497-82e7-cd372bd26aee|Victor J Gianinno|270|I|Gianinno, Gianino and Giannino results could not be distinguished with a second identifier. Obituaries for relatives or namesakes are not an employment source.
24|4ef33c8b-0271-5b0d-b659-3858733e4781|Tasos J Gianiotis|270|A|The group roster transcribes the exact full name and a wartime corporal grade, and the Greek memorial separately records the name. Neither source identifies his personal pre-OSS unit or a civilian job.
26|11674d6a-e197-5049-8c6c-4318ec247734|Philip Giannetti|270|O|The 1943 Army entry gives student status; neither school nor job is identified. The spelling is not replaced with Giannetti namesakes bearing other initials.
27|a3e608a4-5f87-56f1-9c52-c46e7b52f174|Nicholas Giannoni|270|I|Nicholas/Nicola and Giannoni surname leads lacked an item-level wartime identity or dated occupation for this source row.
28|8d7416ed-b14a-5b30-98c8-b06d2a106b06|Thomas Gibb|270|I|The index omits a middle initial. British gazette appointments and American Thomas Gibb obituaries cannot be assigned from the uninitialed name alone.
29|3e75950e-242b-5562-a9c2-b1972f12cc5b|Lawrence J Gibbeney|270|I|The lieutenant filing distinctly spells Gibbeney. The Navy record spells Gibboney and gives a different documented context; a common initial and grade are insufficient to attach it to this row. Keep both filings separate.
30|327b183f-2dc3-5fcc-9b26-9361aafafdb4|Vincent R Gibbia|270|O|The 1944 Army entry gives student, without a named school. Related Gibbia and Giabia names do not establish an earlier institution or employment dates.
31|0dae8d81-ba67-55fe-8be7-da84fc574bf6|Henry Gibbins Jr.|270|I|The naval ship-name record concerns a namesake and does not establish the career of the separate junior lieutenant. Do not transfer the quartermaster career into this filing.
32|cbfbad01-2496-5203-b463-cbe7ad4c122f|John F Gibble Jr.|270|I|Cemetery and Pennsylvania Gibble results do not combine the F initial, Junior suffix and an item-level wartime match. A same-surname newspaper record is not enough to name his employer.
33|3b7eda16-5355-5c10-a886-5fe5d04cea71|Hoyt B Gibbon|270|I|The original surname lacks the final s and must be preserved. The independently matched Army code for Hoyt B. Gibbons is not transferable to this sparse filing.
34|651355fa-872e-5494-acdb-ab7576909cc3|Lawrence J Gibboney|270|I|An official Navy history names Lawrence J. Gibboney in a 1944 Reserve assignment, but no identifier or transfer document bridges the personnel file. The lieutenant Gibbeney spelling is not silently normalized, and the later pharmacy lead is undated relative to OSS.
35|9182ca3f-0d4a-5e81-8836-c469e4e81206|Anne B Gibbons|270|I|Anne and Ann variants and the B initial were checked. No independently linked directory, wartime file or earlier employer chronologically fits the exact filing.
36|a46e0008-b541-5c81-a63d-3779a65961dd|David E Gibbons|270|I|Army and burial leads do not independently match the E initial and dated OSS or civilian record. No same-name role is assigned.
37|40e690cd-b9d8-5197-bc59-963316150c25|Donald F Gibbons|270|O|The matched Army category includes filling-station or parking-lot attendants. It neither names a firm nor distinguishes the business type; it does not support an oil-company employer.
38|aa32d152-d020-5e32-b2cf-f74a2a0387b1|Henry Gibbons|270|I|Later same-name obituaries do not establish a Box 270 identity. Preserve Gibbons as distinct from the Henry Gibbins Junior filing.
39|978c2a8b-8281-5951-b04e-38fbfdaec12b|Hoyt B Gibbons|270|O|The exact-name, nonshared Army link gives a general-farm hand category. No farm is named and the occupation is not copied to the Hoyt B. Gibbon filing.
40|4640c0c6-1125-5f28-b849-f812917543d1|Lorraine N Gibbons|270|I|Several namesakes, including other middle initials and later occupations, lack a dated personnel cross-reference. No school, employer or dates assigned.
41|60528b8d-26cd-5018-9ac4-d7c31901c0bc|Margaret C Gibbons|270|I|Exact and initial variants were checked against wartime and occupation discovery. The common surname requires another identifier before attribution.
42|27f210c0-f886-5c3b-8871-8ffe1ee70f9c|Doris Gibbs|270|I|Several same-name people appear in obituaries and local results. No contemporaneous item ties a specific earlier role to this uninitialed index entry.
43|668ac8e7-d877-5c2b-a758-e2492256c51c|John C Gibbs|270|O|The 1942 Army entry categorizes civilian photography but does not establish a studio, industry, government post or independent practice. It is not transferred to John W. Gibbs.
44|dfe46e67-5af0-540b-806e-62a16b43b851|John W Gibbs|270|I|Several John W. Gibbs burial and local records lack protected or independently dated identity evidence. The different initial excludes transfer from the John C. Gibbs result.
45|b4649192-d031-52cf-8fe9-9f81e632a474|Waldo W Gibbs|270|I|The W initial was retained; military results for other Waldo or Gibbs names did not identify an earlier job or independent wartime link.
46|3d08e0dc-fd44-5b8b-b088-ae2807c9ace7|Wendell S Gibbs|270|I|A 1935 NBC publication names Wendell S. Gibbs as the American representative of the French Broadcasting Company. The contemporary job is real, but no independent source links that radio worker to the OSS filing; it is retained as a lead only."""
ROWS = {int(n): (pid, name, int(box), status, note) for n, pid, name, box, status, note in
        (row.split("|", 5) for row in DATA.splitlines())}
STATUS = {"D": "documented_prewar_employer_found", "O": "occupation_only_found", "A": "requires_archival_review", "I": "needs_identity_review"}
ARMY = {
    2: ("1944-03-11", "001", "accountant or auditor", 170),
    4: ("1943-07-08", "736", "chauffeur or driver of a bus, taxi, truck, or tractor", 174),
    5: ("1943-01-04", "475", "machinist", 173),
    10: ("1942-02-09", "505", "worker building transportation equipment other than automobiles or aircraft", 174),
    13: ("1942-08-24", "768", "packing, filling, labeling, marking, bottling or related work", 174),
    14: ("1942-10-28", "788", "warehousing, storekeeping, handling, loading or unloading worker", 175),
    16: ("1943-03-27", "992", "student", 304),
    20: ("1942-11-03", "525", "carpenter", 174),
    22: ("1942-05-18", "798", "apprentice to a printing trade", 175),
    26: ("1943-04-14", "992", "student", 304),
    30: ("1944-11-10", "992", "student", 304),
    37: ("1943-03-23", "760", "filling-station or parking-lot attendant", 174),
    39: ("1942-05-13", "316", "farm hand on a general farm", 172),
    43: ("1942-04-24", "056", "photographer", 171),
}
DECISION_ROWS = (
    (2, "15694ad7-64f3-593e-9fb3-ac5d1146b046", "accepted"),
    (4, "e205ebf0-fcfb-5c51-85a8-04849694c1c6", "accepted"),
    (5, "db461b8e-f1db-5d68-bccb-b21d5df7689e", "accepted"),
    (6, "61e336a0-52cf-51a3-bb3e-39b3d2cebd45", "accepted"),
    (10, "448bb643-68c2-5f01-9a75-3f4073859d3e", "accepted"),
    (12, "5daa0c18-8912-54b6-9913-e51b3230c294", "accepted"),
    (13, "f417f9da-f5d7-5bb1-b3a1-7d53fe708913", "accepted"),
    (14, "037f4fdf-8d8a-5246-bebe-d44ebe6ab789", "accepted"),
    (16, "7d61089f-c1d8-5ca9-94a8-3f5541460e9f", "accepted"),
    (17, "e1f02945-32e3-513f-933c-d76bfe40d93f", "plausible"),
    (19, "cdba0a49-4376-5454-963e-1564541ac210", "accepted"),
    (20, "49fb7afb-087b-5631-85b7-3a5bed1a8b1c", "accepted"),
    (22, "455943aa-3688-5ee3-8694-81ab4f49112e", "accepted"),
    (26, "3aa8d838-b237-55f2-9ba9-9b99b57be3f5", "accepted"),
    (30, "b4abb367-6d7d-59c0-839f-6f24ae4f64bb", "accepted"),
    (37, "65c6f4ef-04c2-5993-98ef-e9f13be6f61e", "accepted"),
    (39, "1633e3e2-777b-5912-b1df-f2fbbdb15e41", "accepted"),
    (43, "33b87046-829e-5985-a6c1-ec03af472d48", "accepted"),
)
MATCH = {
    1: "The unusually spelled full name and middle initial are compatible with Maxmilian Edward Gevers in the Justice Department register and Maximilian E. Gevers in the 1946 Bankers Trust notice. No independent OSS personnel or assignment record links the bank employee with the index entry, so this match is probable, not confirmed.",
    6: "The October 1944 report agrees on George Ghecas and master-sergeant rank. Independent sources use Checas in Danbury in 1940 and Ghecas in the same city later. The Army protected field and the E initial agree; its birth-year field is also consistent with the memorial's year. Lou Ghecas is separately identified in the 1940 periodical.",
    15: "The Millville Army Air Field paper corroborates a distinctive name and lieutenant rank but gives neither the J initial nor a personnel cross-reference. Military identity and chronology remain provisional.",
    16: "The Army protected identifier is nonshared. The damaged Army given name aligns with the full Harry George Gianakon in the obituary, which independently records World War II Army participation. The G initial is not printed on the original OSS row.",
    24: "The wartime group roster and the memorial corroborate the distinctive exact name and J initial; no individually dated prior posting is established.",
    34: "The naval history uses the exact Gibboney spelling and J initial. The original p. 167 lieutenant row spells Gibbeney; neither filing currently gives an independent crosswalk to the Navy assignment. The entries stay separate.",
}
VARIANTS = {1: "Maximilian E. Gevers; Maxmilian Edward Gevers", 2: "Lou Gevinson", 3: "Clarisse D. Gevrey", 6: "George E. Checas",
            8: "Bruno Ghinazzi", 9: "George Ghizoni", 12: "Gust N. Giamos", 15: "Emilio Gian", 16: "Harry George Gianakon",
            17: "Anthony Giannini", 18: "Angelo Gianaras; Alec Gianaras", 21: "Dominick J. Giangiacomo", 23: "Victor J. Giannino",
            24: "Tasos Gianiotis", 27: "Nicola Giannoni", 29: "Lawrence J. Gibboney", 31: "Henry Gibbins, Jr.",
            32: "John F. Gibble, Jr.", 33: "Hoyt B. Gibbons", 34: "Lawrence J. Gibbeney", 35: "Ann B. Gibbons",
            38: "Henry Gibbons; Henry Gibbins", 40: "Lorraine Gibbons", 46: "Wendell S. Gibbs; French Broadcasting Company"}


def ref(name, locator=None, context=False):
    return dict(source_key=P + name, locator_override=locator, support_type="context_only" if context else "supports")


def sources():
    out = [dict(item, key=P + slug, access_date=DATE, locator=locator)
           for item, slug, locator in zip(official_sources(), ("index", "army", "tech", "codes"), (
               "PDF p. 167, rows 1–46; original spelling, initials, suffixes and grades inspected",
               "ASNEF.FIN.DAT; controlled comparisons for p. 167, Boxes 269–270",
               "Physical PDF pp. 44–46; Army-entry date, name, year-of-birth and civilian occupation fields",
               "Code No. 30; physical PDF pp. 170–175, 304; compare architecture category in scanned print, not OCR",
           ), strict=True)]
    out[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 269–270", rights_notes="Protected values withheld.")
    return out + [dict(source(P + slug, *params), access_date=DATE) for slug, *params in (
        ("bank1962", "https://fraser.stlouisfed.org/files/docs/publications/nfr/commercialwest/commercialwest_19620714.pdf", "Commercial West, July 14, 1962", None, "Commercial West; FRASER, Federal Reserve Bank of St. Louis", "1962-07-14", "Banking Notes, Bankers Trust Co., Max E. Gevers; joining and transfer chronology", C),
        ("bank1946", "https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19460321_section2.pdf", "Commercial and Financial Chronicle, March 21, 1946", None, "Commercial and Financial Chronicle; FRASER, Federal Reserve Bank of St. Louis", "1946-03-21", "Volume 163, issue 4474, section 2; Bankers Trust promotions notice", C),
        ("fara", "https://www.justice.gov/nsd-fara/page/file/991966/dl?inline=", "Report of the Attorney General to Congress on the Administration of the Foreign Agents Registration Act, 1950–1954", "U.S. Department of Justice", "United States Government Printing Office", "1955-06", "Appendix IV, alphabetical list, Maxmilian Edward Gevers; name comparison only", A),
        ("corfu", "https://www.elia.org.gr/userfiles/pdf_archieve/1944%2010-1244%20Ionian%20Islands%2C%20Corfu%2C%20Epirus%2C%20Sagiada%2C%20Zervas%2C%20EDES%2C%20OSS%20Missions%2C%20Sarafis%2C%20EAM-ELAS%2C%20%5B5%20pgs%5D%20226-99-52-4%20%28Admin%29.pdf", "Report on Corfu", "Captain J. Andy Rogers, Office of Strategic Services", "Hellenic Literary and Historical Archive (ELIA–MIET)", "1944-10-12", "Report on Corfu, printed p. 17; George Ghecas, master sergeant; RG 226, entry 99, box 52, folder 4", A),
        ("ahepa", "https://ahepahistory.org/AHEPA-Magazines/1940-Ahepa-Magazines-Opt.pdf", "The Ahepan, January–February 1940", "Order of AHEPA", "Order of AHEPA; AHEPA History archive", "1940", "Printed pp. 35–36; Sons of Pericles sports notes, George Checas, Danbury High School", C),
        ("danbury", "https://war-memorial.org/page/6", "George E. Ghecas memorial plaque", "Danbury War Memorial", "Danbury War Memorial", None, "Plaque inventory, George E. Ghecas; locality and birth-year corroboration; golf career is later", B),
        ("milfield", "https://wyblelibrary.org/newsletters/volume_1/1-12_9-30-1944.pdf", "The Millwheel, September 30, 1944", "Millville Army Air Field", "Robert M. Wyble Research Library", "1944-09-30", "Vol. I, no. XII, front page, Intelligence Section article; Lieutenant Emilio Gian", A),
        ("gianakon", "https://www.legacy.com/us/obituaries/kansascity/name/harry-gianakon-obituary?id=4226386", "Harry George Gianakon Sr. obituary", None, "The Kansas City Star; Legacy.com archive", "2003", "Biographical paragraph on Army participation and the 1948 degree", C),
        ("greekmem", "https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=2", "OSS Greek/U.S. Operational Group memorial roster", "U.S. War Memorials Overseas", "U.S. War Memorials Overseas", None, "Inscribed roster, Alexander G. Gewlas and Tasos J. Gianiotis", C),
        ("greekops", "https://ossog.info/balkans/greek_05.html", "Office of Strategic Services Operational Groups: Greece, Group V", "John L. Sutherland", "OSS Operational Groups history project", None, "Group V roster, Tasos J. Gianiotis", C),
        ("navy", "https://www.marines.mil/Portals/1/Publications/FMFRP%2012-12-II%20History%20of%20Medical%20Dept%20of%20U.S.%20Navy%20in%20WW%20II-Vol%20II.pdf?ver=2012-10-11-164059-387", "History of the Medical Department of the United States Navy in World War II, vol. II", "U.S. Navy Bureau of Medicine and Surgery", "United States Navy; Marine Corps reference publication", None, "Silver Star Medal table, Lawrence J. Gibboney, LT, USNR; October 19, 1944", A),
        ("radio", "https://www.worldradiohistory.com/ARCHIVE-RCA/NBC-Transmitter/NBC-Transmitter-1935-A.pdf", "NBC Transmitter, 1935", "National Broadcasting Company", "National Broadcasting Company; World Radio History scan", "1935", "Staff news, Wendell S. Gibbs and the French Broadcasting Company", C),
    )]


def claim(row, slug, kind, text, paraphrase, match, timing, quality, confidence, refs, affiliation=None):
    locator = f"PDF p. 167 row {row}, Box {ROWS[row][2]}; protected fields withheld"
    return dict(key=P + slug, person_id=ROWS[row][0], affiliation_key=affiliation, claim_type=kind, claim_text=text,
                evidence_paraphrase=paraphrase, identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                source_quality=quality, claim_confidence=confidence, publication_status="published" if confidence == "high" else "publish_qualified",
                sources=[ref("index", locator, True), *refs])


def build_bundle():
    affiliations, claims = [], []
    organizations = [
        dict(key="bankers-trust", canonical_name="Bankers Trust Company", historical_name="Bankers Trust Company of New York",
             aliases=["Bankers Trust Co."], organization_type="bank and trust company", sector="finance_and_banking", city="New York",
             state_or_region="New York", country="United States", normalization_notes="The historical bank name is retained; the London, Paris, and New York offices are not assumed to be separate employers."),
        dict(key="danbury-high", canonical_name="Danbury High School", historical_name="Danbury High School", organization_type="secondary school",
             sector="academia_and_research", city="Danbury", state_or_region="Connecticut", country="United States"),
    ]
    for row, (date, code, role, page) in ARMY.items():
        slug = f"{row}-army"
        timing = "The date is the Army observation, not an employment span or a transfer order. The code names no employer or school."
        refs = [ref("army", f"Army entry on {date}; protected field withheld"), ref("tech", context=True),
                ref("codes", f"Code No. 30, physical PDF p. {page}, category {code}")]
        if row == 4:
            refs.append(ref("greekmem", context=True))
        if row == 16:
            refs.append(ref("gianakon", context=True))
        affiliations.append(dict(key=P + slug, person_id=ROWS[row][0], role_title=role, occupation=role,
                                 relationship_type="student" if code == "992" else "unknown", start_date=date, end_date=date,
                                 date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain",
                                 identity_confidence="high_confidence", claim_confidence="medium", source_quality=A,
                                 publication_status="publish_qualified", research_notes=timing))
        claims.append(claim(row, slug, "occupation", f"The {date} Army entry records the civilian category {role}.",
                            f"The wartime Army field and its official codebook support the category {code}, not a named employer or more specific duty.",
                            MATCH.get(row, "The Army name and a nonshared protected identifier agree with the index."), timing, A, "medium", refs, P + slug))

    banktime = "The trade profile dates joining to 1932 and the New York foreign-division posting to 1938. The date he left for OSS and the immediacy of the bank position are not established."
    affiliations.append(dict(key=P + "gevers-bank", person_id=ROWS[1][0], organization_key="bankers-trust", organization_name_as_found="Bankers Trust",
                             role_title="foreign division staff member", relationship_type="employment", employer_name_status="named", start_date="1938",
                             date_precision="Joined the company in 1932; New York staff from 1938; end date unknown", city="New York", state_or_region="New York",
                             country="United States", pre_oss_temporal_basis="documented_prewar", identity_confidence="probable", claim_confidence="medium",
                             source_quality=C, publication_status="publish_qualified", research_notes=banktime))
    claims.append(claim(1, "gevers-bank", "other_pre_oss_affiliation", "A probable match to this filing joined Bankers Trust in 1932 and its New York foreign-division staff in 1938.",
                        "A retrospective trade profile dates his hiring and New York assignment. A 1946 trade notice gives the Maximilian E. form and independently places him in Bankers Trust's Foreign Department.",
                        MATCH[1], banktime, C, "medium", [ref("bank1962"), ref("bank1946"), ref("fara", context=True)], P + "gevers-bank"))
    schooltime = "A January–February 1940 issue names him with the Danbury High School team before wartime service. Enrollment dates and graduation are not known. This was not employment."
    affiliations.append(dict(key=P + "ghecas-school", person_id=ROWS[6][0], organization_key="danbury-high", organization_name_as_found="Danbury High School",
                             role_title="student and varsity football player", relationship_type="student", date_precision="Attested in the Jan.–Feb. 1940 issue only",
                             city="Danbury", state_or_region="Connecticut", country="United States", pre_oss_temporal_basis="documented_prewar",
                             identity_confidence="high_confidence", claim_confidence="high", source_quality=C, publication_status="published", research_notes=schooltime))
    claims.append(claim(6, "ghecas-school", "other_pre_oss_affiliation", "A 1940 report names George Checas as a Danbury High School varsity player before his wartime service.",
                        "The periodical identifies the student team and gives the Checas spelling. The official wartime report gives the Ghecas spelling and master-sergeant rank. The local memorial independently identifies George E. Ghecas with Danbury.",
                        MATCH[6], schooltime, C, "high", [ref("ahepa"), ref("corfu"), ref("danbury")], P + "ghecas-school"))
    claims.extend([
        claim(15, "gian-millville-lead", "identity", "The Millville Army Air Field paper lists Lieutenant Emilio Gian in September 1944.",
              "The wartime newspaper identifies a lieutenant of this name in the Intelligence Section. It does not establish that this is the same OSS filing.", MATCH[15],
              "This is a dated wartime lead, not evidence that Millville preceded OSS or that Gian held a particular earlier civilian job.", A, "medium", [ref("milfield")]),
        claim(24, "gianiotis-roster", "identity", "A roster and memorial list Tasos J. Gianiotis among the wartime OSS personnel in Greece.",
              "The operational-group roster gives the full name and corporal grade. The memorial roster independently records the exact name.", MATCH[24],
              "Both sources concern OSS-era service, not an individual transfer or civilian employment before OSS.", C, "medium", [ref("greekops"), ref("greekmem")]),
        claim(34, "gibboney-navy-lead", "identity", "A Navy history lists a Lawrence J. Gibboney in the Naval Reserve in October 1944.",
              "The Silver Star table gives the name, lieutenant grade, date and unit. No original source links that entry to either indexed folder.", MATCH[34],
              "The wartime Navy listing cannot be assigned as an earlier OSS predecessor for either record.", A, "medium", [ref("navy")]),
        claim(46, "gibbs-radio-lead", "identity", "An NBC staff publication gives a prewar radio-work lead for the name Wendell S. Gibbs.",
              "The 1935 article describes a same-name former guide lieutenant as representative of the French Broadcasting Company. No wartime record connects him to this particular index row.",
              ROWS[46][4], "The 1935 job is established for the name in the article, not for the uncorroborated OSS identity.", C, "medium", [ref("radio")]),
    ])

    reviewed = {1: 4, 2: 5, 4: 5, 6: 7, 9: 2, 15: 2, 16: 5, 24: 3, 29: 2, 31: 2, 34: 3, 46: 2}
    uncertain = {1, 2, 3, 6, 9, 11, 12, 15, 16, 17, 19, 22, 28, 29, 31, 33, 34, 38, 40, 44, 46}
    actions = {
        1: "Check Box 269 and Bankers Trust appointment or leave files for the wartime personnel bridge and exact end of civilian work.",
        2: "Compare Box 269 with original District of Columbia Guard and civil-service records. Do not derive accounting employer, boxing affiliation or pre-OSS unit from geography alone.",
        6: "Review Box 269, local school records, and dated Army orders for the name variant and the interval from school to service. Leave the unverified occupational code unpublished.",
        12: "Keep the matched Army identity but seek a separately dated directory or personnel record; 000 does not identify an architect.",
        15: "Compare Box 270 with Millville personnel orders and look for exact commissioning and assignment dates.",
        17: "Compare the Box 270 dossier and original Army card; do not propagate Giannini or its occupation as confirmed.",
        24: "Seek Box 270 and individual prior Army assignment orders. A recruiting-pool history does not establish this person's immediate predecessor.",
        29: "Request both Box 270 folders. Compare with Navy orders without assuming Gibbeney and Gibboney are the same person.",
        33: "Compare both separately indexed Hoyt B. names in Box 270; do not transfer the Army occupation without a folder-level cross-reference.",
        34: "Compare both Box 270 personnel folders and the original Naval Reserve commission and award orders for an independent identity bridge.",
        46: "Compare Box 270 and NBC staff files for a wartime linkage to the 1935 radio appointment; identify the firm under the historical name before asserting employment.",
    }
    accepted = {n for n, _, decision in DECISION_ROWS if decision == "accepted"}
    updates, attempts = [], []
    for row, (pid, name, box, status, note) in ROWS.items():
        conf = "high_confidence" if row in accepted else "probable" if row in {1, 15, 24} else "ambiguous"
        evidence = MATCH.get(row) or ("The Army name and a nonshared protected field agree with the index row." if row in accepted else note)
        action = actions.get(row, f"Compare the Box {box} personnel file with a dated directory, military order or institution record to establish a prior affiliation.")
        updates.append(dict(person_id=pid, identity_status=conf, identity_evidence=evidence, research_status=STATUS[status],
                            manual_review_required=conf != "high_confidence", archival_review_priority="high", next_action=action,
                            name_variants=[VARIANTS[row]] if row in {6, 16} else None))
        query = (f'Index PDF p. 167/{row}: "{name}" with OSS, WWII, 1940 or 1942, prewar occupation, employer and obituary. '
                 f'Compare official index, Army candidate where present and exact/variant search terms: {VARIANTS.get(row, name)}.')
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review", query_text=query,
                             query_variant_type="cohort_exact_index_military_and_occupation_discovery", started_at=DATE + "T03:23:10-05:00",
                             completed_at=DATE + "T03:29:10-05:00", outcome="source_reviewed", sources_reviewed=reviewed.get(row, 4 if row in ARMY else 2 if row in accepted else 1),
                             candidate_sources_rejected=int(row in uncertain), rejection_reasons=note if row in uncertain else None,
                             research_notes=note, next_action=action, attempt_number=1, research_agent_version="before-oss-b1077-p167-v1"))
    return dict(bundle_version="batch-1077-p167-v1", reviewer="Before OSS page 167 research review", sources=sources(),
                organizations=organizations, affiliations=affiliations, claims=claims, person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, cid, decision in DECISION_ROWS:
            writer.writerow(("candidate_match", cid, decision, MATCH.get(row, ROWS[row][4]), "Before OSS page 167 reviewer", "army-page167-v1"))
