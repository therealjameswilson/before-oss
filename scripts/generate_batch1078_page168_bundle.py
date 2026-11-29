"""Replay the researched page 168 cohort without exposing protected identifiers."""
from __future__ import annotations

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official_sources
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1077_giannaris_bundle import BOARD
from scripts.generate_batch1078_gilboy_bundle import C, DATE

P = "b1078-p168-"
OUTPUT = ROOT / "research/evidence-page168-gibbs-gilboy-review_batch-1078_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1078.csv"
DATA = """1|fca8f64f-28fc-5f75-b542-034c6dc71336|William J Gibbs|270|I|The common name and J initial return multiple military and other namesakes. No nonshared Army match or independent dated employer was established; do not carry over results from a page 167 Gibbs.
2|d29e39fe-d977-5ad2-ac5d-b1c9b702d78c|Anthony J Gibella|271|O|The Army-entry category concerns textile manufacturing. The company, exact task, and interval from Army entry to OSS are unknown.
3|13c212f1-6872-5949-a8ea-04aec27b3d7b|Frederic E Gibert Jr.|271|O|The 1942 Army source records student but names no institution. The older Frederic E. Gibert cited in a 1911 real-estate journal is not evidence of the Junior filing's occupation.
4|178bcf42-433c-51b3-ab54-4adb9d0ae332|Michael Giblin|271|I|The index provides no middle initial or rank. New York guard results use different given names or initials; the employment of same-name people cannot safely be attributed.
5|15869e14-8524-53e4-836d-936f4feb859c|Walter M Giblin Jr.|271|I|Midcentury local directories name a Walter M. Giblin Jr.; these do not bridge the colonel-grade filing or establish prewar chronology. The same-family-name genealogy lead is not evidence.
6|492ce4d7-4e45-5b58-8ec3-2573f98bf212|Raymond H Gibney|271|O|The 1942 Army record gives oiler of machinery, which does not mean oil-company employment. No machines, business sector, firm or dates of work are named.
7|ae0d28dd-c027-5799-829c-280f30240ddb|Alice E Gibson|271|X|The private identifier also occurs on the Alice E. St. Clair filing (p. 442, row 34, Box 735). There is no alias or folder cross-reference proving these are one person. A younger same-name burial result cannot establish employment.
8|f1f73b48-4456-5811-8d20-935f0c9bc80e|Carroll M Gibson|271|I|Exact and Carroll/Carrol surname searches did not yield a compatible protected match and dated earlier role. The C- or other initial military results do not provide an identity bridge.
9|3c9cfb1d-9d92-5fa6-b7f2-cd066aa4051f|Harold C Gibson|271|A|The Allied index note and initials are compatible with the British intelligence officer Harold Charles Lehr or Lehrs Gibson. Archival scholarship documents Prague in the 1930s. A British Foreign Office honor later names him, but neither record proves a transfer into OSS or that a transfer occurred.
10|edb4f18d-85df-5b19-b6a9-0eeb1f78e2be|John W Gibson|271|O|The Army record gives the actors-and-actresses category; an entertainer, theater, studio, or exact role cannot be selected from broad same-name results.
11|f7981526-1da0-53cf-b879-8bbf90288a93|Mary V Gibson|271|I|Exact and initial-free searches returned several directory and obituary namesakes without a case-specific wartime link, employer or hire date.
12|3c69d2ee-8545-52f8-a2e1-3a8dc0decd4a|Nina Gibson|271|I|There are multiple census namesakes and later Nina Gibson results; the younger public figures and the Ohio burial lead do not link to the uninitialed OSS row.
13|d8289ce5-cbb7-5969-8bd1-5de9425d0460|Thomas N Gibson|271|I|Public military and obituary leads for Thomas Gibson do not corroborate the N initial plus an independent wartime identifier for this person.
14|ae296c18-78fc-5b6a-b058-4a3d42928c81|Virginia Gibson|271|I|The television performer and several unrelated later Virginia Gibson obituaries do not establish the identity of this uninitialed wartime filing.
15|d2a02323-c0dd-5b92-ab57-b65d9853ed76|Ethel B Giddens|271|I|The exact name, B initial and Ethel Giddens variant did not establish a dated employer or a wartime cross-reference. Do not substitute a later namesake.
16|6debd6e5-50e7-5677-a9e6-b1c215728b6b|Maguin Giddings|271|O|The original OSS and Army spelling agrees. The category covers filling-station or parking-lot attendants and neither selects the business type nor names a company. Maguin used as a given name elsewhere is not a cross-reference.
17|4258aa14-6a3c-54e1-a04b-9f8fd1b008b5|Paul F Giddis|271|O|The Army code covers bookkeepers and nonbank cashiers. Later namesake and family results do not establish the employer or which role applies.
18|50ca646d-9c00-5f51-8bbd-3a3dd9356da8|James B Gidney|271|I|Dartmouth's class notes document a namesake at Dartmouth; Kent State sources document a much later historian. Neither connects the subject of the record to OSS. Do not infer a wartime academic employer.
19|3885c077-7b09-561d-adc4-21006f34efc0|John A Giebel|271|I|The D.C. record lead for John Aloysius Giebel and a school honor roll's wartime Giebel Junior are not linked; the latter is not the same full name. Compare Giebel and Geibel without treating the variant as confirmed.
20|84a11848-f218-5fca-b75b-b235523fdded|Michael Giella|271|O|The linked Army category is construction foreman. The Albany-entry Michael J. Giella lead has a different protected field and is not used. No contractor, building trade or job site is inferred.
21|707c0f20-98ec-58a0-8185-9db9e36debe9|Rachel Giese|271|I|A 1936 Iowa paper identifies a same-name scholarship recipient. No wartime evidence bridges her to this personnel row. The award would establish study, not paid work; a modern journalist is also excluded.
22|cc2b64d9-865f-553e-8892-8119af2eac5d|Daniel J Giesler|271|O|The Army entry gives student as a civilian status. No school, date of graduation or job is given; no same-name school listing is attributed.
23|d2e41e7d-45f0-59b5-a195-6fd39253236d|Lorriane E Gietler|271|I|The original Lorriane spelling is clear. Lorraine and Gietler/Gietl search forms gave no wartime cross-reference. None is treated as an authenticated variant.
24|87582a66-6177-5e37-abe8-4e6150c2e31f|Alexander Gifford|271|I|British memorial and other same-name military records give no independently linked posting or earlier employer for this uninitialed entry.
25|ffc28d5a-937f-53a1-a7ae-06efcacb5028|Jacob Giganti|272|I|Jacob, Jack and Giganti variants and wartime searches did not yield an exact structured match or dated employer. Similar Gigante names are not substituted.
26|f0b1244d-c6a3-536c-9b6a-f2ccbc5f8155|Eugenio D Giglio|272|I|Eugenio and Eugene variants return other Giglio military personnel but no protected match or dated earlier employer for the D-initial filing.
27|8aaf1d13-fbc5-5f44-90e3-cdeb12d8d59c|Nicholas Giglio|272|I|There are several New York and Navy or Marine namesakes; none has an independent cross-reference to this uninitialed index row. No assignment or occupation is transferred.
28|743c2a4e-76d4-5e8b-9689-5ea495b70e60|Frank B Gigliotti|272|D|Contemporary Oregon reporting identifies Frank B. Gigliotti as pastor at the Presbyterian church in Baker in 1932. Scholarship connects the Presbyterian minister Frank Bruno Gigliotti to OSS. A later California ministry and government-board lead do not yet establish the immediate transition.
29|65c2c4ee-1eba-5a6d-8473-016ee81d2f64|Tony J Gigliotti|272|I|Tony/Anthony searches do not link this J-initial filing to individually dated work or another unit; Frank B. Gigliotti's ministry and OSS evidence are not transferable.
30|a5a8e842-7ba5-5f0e-bdbc-633f25649c3b|Carlo R Gilardi|272|D|The 1944 OSS proceedings record Gilardi's own statement that he worked for Donovan's law firm before joining in April 1943. No salary record or appointment establishes employee status, the gap between roles or the office location.
31|875f025a-c63a-53a9-8137-82048d4bb7e4|Charles F Gilbert|272|O|The 1941 Army civilian occupation is electrician; the source does not identify any utility, contractor or self-employment.
32|f424b750-2a39-5337-b47d-00e333b3a59e|Charlotte Gilbert|272|D|The obituary directly links Charlotte J. Gilbert's work in Army intelligence during World War I with later OSS service. Her duties, unit, military or civilian grade and intervening employment remain unknown.
33|e46713ed-44b4-5385-a48d-cf8b18c541b8|Daniel Gilbert|272|O|The 1943 Army civilian code covers public officials not elsewhere classified. A 1945 OSS general order corroborates wartime identity but does not name the earlier jurisdiction, office, or employer.
35|d006d1e7-2366-5bb4-bcd3-dc9a23c108f2|George F Gilbert|272|I|Several public namesakes and wartime records lack a second identifier for the F-initial entry. No dated prior work is safely attributable.
36|44970d88-7b5a-5acb-a8d5-56f91bab761f|Jerome Gilbert|272|I|The broad searches combine several wartime and postwar namesakes; the item-level name, rank, locality or service linkage needed for this uninitialed entry is lacking.
37|c9324b5f-9868-5964-8924-94cba05678e5|Raymond L Gilbert|272|I|Later directory and same-name burial or service leads do not independently corroborate the L-initial filing. No job is assigned.
38|be1d6a54-c35e-568d-bfde-7a8f4f4ed995|Robert P Gilbert|272|O|The Army category covers machine shop and related work not elsewhere classified. Later namesake results do not narrow the occupation or identify a company.
39|ed398519-368a-53d9-a57c-515da2e963b7|Rodney Gilbert|272|D|Syracuse's paper inventory connects the newspaper correspondent with OSS. Bickers's archival study identifies the North China Daily News editorial job in 1927 and departure from the staff in 1929. The 1943 Herald Tribune byline does not establish the exact transition into OSS.
40|3882b0c1-7d33-56cd-b15d-c61025328ab1|Roland I Gilbert|272|O|The Army field gives a sales-clerk category. Neither the type of goods nor the business is specified; later Gilbert results are not transferred.
41|f69a4090-e1b0-568a-bcfe-ebf2b6818a2d|Sigurd T Gilbertson|272|X|The index says Sigurd T.; the Army record reached through the protected field says Tom. An informal roster's Sigard spelling does not reconcile these records. Do not assign the carpenter occupation.
42|e1688105-fff3-5b6c-b0ba-40852d1b8fac|Tom Gilbertson|272|X|This is a separate uninitialed index filing without a protected cross-reference. The Tom Gilbertson Army record reached from Sigurd T.'s row is not attributed to this filing. Later publication by another Tom is not evidence for either person.
43|aa010391-13e8-594e-99f9-06ffa039c4c4|Warren A Gilbertson|272|I|Naval name searches gave a Walter G. namesake and other Gilbertsons, without an independent match to Warren A. Neither a prior unit nor employment is documented.
45|48b7b0e5-50f5-53b7-bf74-230254110915|Sarah P Gilboy|272|I|Sarah, Sara and the P initial did not yield a wartime cross-reference or independently dated employment. Elizabeth W. Gilboy's academic history is not attributable to Sarah."""
ROWS = {int(n): (pid, name, int(box), status, note) for n, pid, name, box, status, note in
        (line.split("|", 5) for line in DATA.splitlines())}
STATUS = {"D": "documented_prewar_employer_found", "O": "occupation_only_found", "A": "requires_archival_review",
          "I": "needs_identity_review", "X": "conflicting_sources"}
ARMY = {
    2: ("c3d24011-841d-5bb7-bd41-e93ea9380037", "1942-11-21", "619", "textile manufacturing work, not elsewhere classified", 173),
    3: ("22807599-b10e-5e16-99ea-053e52242798", "1942-08-28", "992", "student", 304),
    6: ("867b3b6e-766d-5020-bb78-96dee37525c1", "1942-12-09", "971", "oiler of machinery", 175),
    10: ("3841260f-8f0c-514a-8036-edd40194f4e1", "1941-11-21", "002", "actor or actress", 170),
    16: ("956220c4-37ed-5932-8b23-40f353e98d9b", "1942-05-13", "760", "filling-station or parking-lot attendant", 174),
    17: ("b5b9cea8-942d-5ac6-a994-4cb4afffa80f", "1943-10-04", "101", "bookkeeper or cashier, other than bank cashier", 171),
    20: ("03e1b672-15cd-55d3-8313-14be8cb6ce1e", "1943-05-13", "594", "construction foreman", 175),
    22: ("fa9efda3-b8c5-5051-93f9-b31079f82383", "1944-06-02", "992", "student", 304),
    31: ("e0ac99f8-bb19-5a36-b747-8ce55847bd87", "1941-03-10", "497", "electrician", 174),
    33: ("79883df6-59e4-54e8-92b9-66861c10f506", "1943-04-19", "094", "public official, not elsewhere classified", 171),
    38: ("183309ad-f3fc-5c26-af90-7a9b9c8517b4", "1942-12-02", "678", "machine shop and related work, not elsewhere classified", 173),
    40: ("c221fc5d-c612-51bb-bfa1-54ed0beb1545", "1943-04-15", "170", "sales clerk", 171),
}
PROBABLE = {9}
HIGH = {28, 30, 32, 39, *ARMY}
STATUS_OVERRIDE = {30: "requires_archival_review", 32: "requires_archival_review"}
VARIANTS = {9: "Harold Charles Lehr Gibson; Harold Charles Lehs Gibson", 18: "James B. Gidney; J. B. Gidney",
            19: "John A. Giebel; John A. Geibel", 23: "Lorriane E. Gietler; Lorraine E. Gietler",
            25: "Jacob Giganti; Jack Giganti; Jacob Gigante", 26: "Eugenio D. Giglio; Eugene D. Giglio",
            28: "Frank Bruno Gigliotti", 29: "Tony J. Gigliotti; Anthony J. Gigliotti",
            31: "Charles F. Gilbert; Technician Fourth Grade", 32: "Charlotte J. Gilbert",
            41: "Sigurd T. Gilbertson; Sigard Gilbertson", 45: "Sarah P. Gilboy; Sara P. Gilboy"}
ACTION = {
    7: "Request both separately filed dossiers, including Alice E. St. Clair; compare civilian appointment metadata before assigning an alias or employment.",
    9: "Review Box 271 and original British Foreign Office and liaison files to confirm which Harold Gibson is indexed, and whether a prior assignment or liaison relationship is dated specifically.",
    18: "Compare Box 271 with Dartmouth alumni records and Kent State's early faculty files before linking the historian; wartime class notes alone do not establish the OSS match.",
    21: "Compare Box 271 with the Iowa student records and wartime personnel register; do not convert a scholarship into employment.",
    28: "Compare Box 272 with Presbyterian personnel records and California appointment minutes to establish the role immediately before OSS.",
    30: "Compare Box 272 with any surviving firm appointment and payroll records; retain the board statement verbatim as a self-reported work relationship, not verified staff employment.",
    32: "Consult Box 272 and wartime civilian appointment records for the precise World War I Army organization, duties, and employer immediately before OSS.",
    33: "Consult Box 272 and contemporary civil registers for the office, jurisdiction and employer. The 1945 order documents service with OSS after entry.",
    39: "Compare dated New York Herald Tribune staff rosters and Syracuse correspondence with Box 272 to establish the chronology around joining OSS.",
    41: "Compare both Box 272 filings and the original Army card; require affirmative evidence before linking either filing to the discrepant record.",
    42: "Compare the separately indexed Tom and Sigurd T. files. Keep the civilian code withheld pending resolution of the protected-field and name conflict.",
}
MATCH = {
    9: "Initials, the British Army note, and a later British record naming Harold Charles Lehs Gibson are mutually consistent with the intelligence officer. No personnel-file cross-reference proves that the two records concern the same individual.",
    28: "The rare name and B initial match the 1932 Oregon newspaper. Contemporary reporting places the Presbyterian minister in Baker; archival scholarship identifies Frank Bruno Gigliotti as a Presbyterian minister and OSS official.",
    30: "The OSS interview's uncommon name and civilian role agree with the index; Ellison independently transcribes the exact Carlo R. Gilardi name in wartime records concerning the same assignment.",
    32: "The obituary both supplies the J initial and explicitly records the subject's OSS service as well as work with Army intelligence; the index gives the same full first and last name without the middle initial.",
    33: "The Army entry and the March 1945 OSS general order each agree with the index name and nonshared protected field. The wartime order identifies him as a sergeant.",
    39: "The rare exact name, Syracuse finding aid's explicit OSS correspondence and World War II work, and contemporary diplomatic records of his journalism corroborate the identification.",
}


def ref(slug, locator=None, *, context=False):
    return dict(source_key=P + slug, support_type="context_only" if context else "supports",
                locator_override=locator)


def source_rows():
    entries = [dict(x, key=P + slug, access_date=DATE, locator=locator) for x, slug, locator in
               zip(official_sources(), ("index", "army", "tech", "codes"), (
                   "PDF p. 168, printed rows 1–46; name, rank and suffix compared visually",
                   "ASNEF.FIN.DAT; protected comparisons for OSS PDF p. 168",
                   "Physical PDF pp. 44–46; name, Army-entry date and civilian-occupation fields",
                   "Code No. 30; physical PDF pp. 170–175 and p. 304; interpreted only alongside exact Army data",
               ), strict=True)]
    entries[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 270–272", rights_notes="Protected identifiers withheld.")
    params = (
        ("board", BOARD, "OSS board proceedings, May 1944", "Office of Strategic Services",
         "Hoover Institution Library & Archives Digital Collections", "1944-05", "Printed p. 11, item XXIX; Carlo Gilardi interview", A),
        ("ellison", "https://eucmh.com/2022/06/14/allied-front-line-intelligence-in-ww2-germany-ii-keith-ellison/3/",
         "Front-Line Intelligence in WW2 – Allies (2)", "Keith Ellison", "European Center of Military History", "2022-06-14",
         "Part 3, Naples–Rome S Force account, Carlo R. Gilardi, discussion keyed to note 26", C),
        ("firm", "https://archive.dartmouthalumnimagazine.com/article/1943/2/1/letters", "Letters, February 1943", None,
         "Dartmouth Alumni Magazine", "1943-02", "Biographical item for George M. Newton; historical firm name", C),
        ("oregon", "https://oregonnews.uoregon.edu/lccn/sn96088460/1932-02-09/ed-1/seq-4.pdf", "The Albany Democrat-Herald, February 9, 1932",
         None, "Albany Democrat-Herald; University of Oregon Libraries", "1932-02-09", "Printed p. 4; report on Frank B. Gigliotti's church lecture and Baker pastorate", C),
        ("hutchinson", "https://www.rivisteweb.it/doi/10.14647/92605", "The Emergence of Protestant Statecraft and the Question of Religious Liberty in Italian-American Relations, in the 1940s",
         "Mark Hutchinson", "Memoria e Ricerca; il Mulino", "2019", "Issue 1/2019, pp. 45–62, abstract; Frank Bruno Gigliotti, Presbyterian ministry and connection to OSS", C),
        ("prague", "https://www.ustrcr.cz/wp-content/uploads/2017/10/Zadame-trest-smrti-1.pdf", "Žádáme trest smrti! I",
         None, "Institute for the Study of Totalitarian Regimes (ÚSTR)", "2008",
         "Editorial footnote identifying Harold Charles Gibson and his 1930s SIS work under passport-office cover in Prague", B),
        ("gazette", "https://www.thegazette.co.uk/London/issue/37977/supplement/2576/data.pdf", "Supplement to The London Gazette, June 12, 1947",
         "The London Gazette", "The London Gazette", "1947-06-12", "Printed p. 2576; Harold Charles Lehs Gibson, Department of the Foreign Office", A),
        ("charlotte", "https://www.washingtonpost.com/archive/local/1981/01/06/exregistry-chief-with-cia-charlotte-gilbert/fc641502-a760-464f-bf55-d8e09f815b2c/",
         "Ex-Registry Chief With CIA Charlotte Gilbert", None, "The Washington Post", "1981-01-06",
         "Opening biographical paragraphs; Army intelligence during World War I and later OSS", C),
        ("order", "https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf", "OSS order announcing Normandy campaign participation credit",
         "Office of Strategic Services", "National Archives, JFK Assassination Records Collection", "1945-03-01",
         "NARA release 104-10165-10120; roster, 54th SCI Unit; Daniel Gilbert, sergeant; protected field withheld", A),
        ("syracuse", "https://library.syracuse.edu/digital/guides/g/gilbert_r.htm", "Rodney Gilbert Papers",
         "Special Collections Research Center", "Syracuse University Libraries", None,
         "Biographical History and Scope and Contents; North China Daily News and World War II OSS material", B),
        ("bickers", "https://research-information.bris.ac.uk/files/34815790/Bickers_Thesis_1992.pdf",
         "Changing British Attitudes to China and the Chinese, 1928–1931", "Robert Bickers",
         "School of Oriental and African Studies, University of London; Bristol Research Portal",
         "1992", "Printed p. 40 and nn. 69–70; Gilbert on the North China Daily News staff and his 1929 departure", C),
        ("frus1929", "https://history.state.gov/historicaldocuments/frus1929v02/d750", "Memorandum by the Counselor of Legation in China (Perkins) of a Conversation With the Chinese Minister for Foreign Affairs",
         "Mahlon F. Perkins", "U.S. Department of State, Office of the Historian", "1929-02-18",
         "FRUS, 1929, Volume II, document 750, notes 46–48; Gilbert, publications, and departure from China", A),
        ("frus1943", "https://history.state.gov/historicaldocuments/frus1943China/d84",
         "The Acting Secretary of State to the Chargé in China (Atcheson)", "Sumner Welles", "U.S. Department of State, Office of the Historian",
         "1943-08-20", "FRUS, 1943, China, document 84; August 16 Herald Tribune article by Rodney Gilbert", A),
    )
    return entries + [dict(source(P + slug, *fields), access_date=DATE) for slug, *fields in params]


def build_bundle():
    organizations = [
        dict(key="firm", organization_id="41d7a107-a9e1-5b19-92ac-ddef680f8c45",
             canonical_name="Donovan, Leisure, Newton & Lumbard", historical_name="Donovan, Leisure, Newton & Lumbard",
             aliases=["Donovan, Leisure, Newton and Lumbard"], organization_type="law firm", sector="law",
             city="New York City", state_or_region="New York", country="United States",
             normalization_notes="Historical firm name retained exactly; no postwar successor is substituted."),
        dict(key="baker", canonical_name="Presbyterian Church (Baker, Oregon)", historical_name="Presbyterian church at Baker",
             organization_type="Presbyterian congregation", sector="labor_nonprofit_and_religion", city="Baker",
             state_or_region="Oregon", country="United States", normalization_notes="The contemporary newspaper identifies the church by denomination and town; no modern successor is presumed."),
        dict(key="daily-news", canonical_name="North China Daily News", historical_name="North-China Daily News",
             aliases=["The North-China Daily News"], organization_type="newspaper", sector="journalism_and_media",
             city="Shanghai", country="China", normalization_notes="The daily title is kept separate from the weekly North China Herald; the period source does not give an individual permanent workplace."),
        dict(key="army", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4", canonical_name="United States Army",
             historical_name="U.S. Army", aliases=["Army", "Army Airborne"], organization_type="military service", sector="military",
             country="United States", normalization_notes="Existing primary Army organization reused; Army Airborne and paratrooper wording remains on the individual affiliations."),
    ]
    affiliations, claims = [], []
    private_match = "The exact indexed name and a nonshared protected field agree with the Army record."

    def record(row, slug, text, paraphrase, timing, quality, confidence, citations, aff=None, kind="other_pre_oss_affiliation"):
        pid, _, box, _, _ = ROWS[row]
        match = MATCH.get(row, private_match)
        pub = "published" if confidence in {"confirmed", "high"} else "publish_qualified"
        if aff is not None:
            affiliations.append(dict(key=P + slug, person_id=pid, identity_confidence="high_confidence",
                                     claim_confidence=confidence, source_quality=quality, publication_status=pub,
                                     research_notes=timing, **aff))
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=P + slug if aff is not None else None,
                           claim_type=kind, claim_text=text, evidence_paraphrase=paraphrase,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=pub,
                           sources=[ref("index", f"PDF p. 168 row {row}, Box {box}; protected fields withheld", context=True),
                                    *citations]))

    for row, (_, date, code, role, page) in ARMY.items():
        refs = [ref("army", f"Army entry on {date}; protected field withheld"), ref("tech", context=True),
                ref("codes", f"Code No. 30; physical PDF p. {page}, category {code}")]
        if row == 33:
            refs.append(ref("order", context=True))
        record(row, f"{row}-army", f"The {date} Army entry gives the civilian category: {role}.",
               f"The Army entry and codebook identify category {code}; the underlying occupation or status is not a named employer.",
               "The date is the Army observation, not an employment span or proof of the immediate OSS predecessor.",
               A, "medium", refs, dict(relationship_type="student" if code == "992" else "unknown", role_title=role,
                                      occupation=None if code == "992" else role, start_date=date, end_date=date,
                                      date_precision="Army-entry observation only", pre_oss_temporal_basis="temporal_relation_uncertain"),
               kind="occupation")

    record(28, "gigliotti-baker", "Frank B. Gigliotti was pastor of the Presbyterian church in Baker, Oregon, by February 1932.",
           "The contemporary Oregon paper names his pastorate. Hutchinson independently identifies Frank Bruno Gigliotti as a Presbyterian minister and OSS official.",
           "The paper establishes the role in 1932 only. It does not establish the pastorate's full dates or what he was doing immediately before OSS.",
           C, "high", [ref("oregon"), ref("hutchinson")],
           dict(organization_key="baker", organization_name_as_found="Presbyterian church at Baker", relationship_type="employment",
                employer_name_status="named", role_title="pastor", city="Baker", state_or_region="Oregon", country="United States",
                date_precision="Attested February 1932; appointment and departure dates unknown", pre_oss_temporal_basis="documented_prewar"))
    record(30, "gilardi-firm", "Carlo Gilardi told an OSS board that he had worked for Donovan's law firm before joining OSS in April 1943.",
           "The board attributes this account to Gilardi. The 1943 Dartmouth publication independently identifies the firm's historical name, but not his employment terms.",
           "The chronology is explicit in his report; the exact gap, terms and nature of work are not independently established. Neither the last-civilian nor the immediate flag is asserted.",
           A, "medium", [ref("board"), ref("ellison", context=True), ref("firm", context=True)],
           dict(organization_key="firm", organization_name_as_found="Donovan, Leisure, Newton and Lombard",
                role_title="undercover investigator (self-reported)", relationship_type="professional_affiliation",
                date_precision="Before the reported April 1943 OSS entry; start and end unknown", pre_oss_temporal_basis="probable_immediate"))
    record(32, "charlotte-army", "A published obituary reports that Charlotte J. Gilbert worked in Army intelligence during World War I.",
           "The obituary separates her earlier Army intelligence work from later OSS service. Neither a particular unit nor mode of appointment is named.",
           "The reported work clearly predates OSS. There is no evidence here identifying what she did between the two wars or ruling out other work.",
           C, "medium", [ref("charlotte")],
           dict(organization_key="army", organization_name_as_found="Army intelligence", role_title="Army intelligence work; specific job unknown",
                relationship_type="government_assignment", date_precision="World War I; detailed dates and appointment status not established",
                pre_oss_temporal_basis="documented_prewar"))
    record(39, "rodney-newspaper", "Rodney Gilbert worked for the North China Daily News in the 1920s.",
           "Bickers identifies Gilbert as an editor in 1927 who left the staff in 1929. Syracuse identifies the same correspondent as doing later OSS work.",
           "The paper is attested in 1927–1929, and the diplomatic record notes his departure from China in 1929. This was an earlier employer, not his identified final civilian employer.",
           C, "high", [ref("bickers"), ref("syracuse"), ref("frus1929", context=True), ref("frus1943", context=True)],
           dict(organization_key="daily-news", organization_name_as_found="North China Daily News", role_title="correspondent; editor",
                relationship_type="employment", employer_name_status="named", country="China",
                date_precision="Editor in 1927; left staff in 1929; start date unknown", pre_oss_temporal_basis="documented_prewar"))
    record(9, "gibson-british-lead", "The British intelligence officer Harold Charles Gibson is a plausible match to the Allied filing.",
           "The Czech archival edition identifies an officer in Prague in the 1930s. A later gazette notice names a compatible British Foreign Office official.",
           "The Prague work predates OSS for the plausible candidate, but no direct transfer or individual linkage is established; no pre-OSS affiliation is attributed.",
           B, "medium", [ref("prague"), ref("gazette", context=True)], kind="identity")
    record(33, "daniel-oss-identity", "A 1945 OSS order identifies Daniel Gilbert as a sergeant of the 54th SCI Unit.",
           "The campaign-participation roster matches the name and protected field; the protected value is not reproduced.",
           "The order establishes his wartime OSS identity, not a prior posting, date of transfer, or civilian workplace.", A, "confirmed",
           [ref("order")], kind="identity")

    updates, attempts = [], []
    for row, (pid, name, box, code, note) in ROWS.items():
        confidence = "conflicting" if code == "X" else "high_confidence" if row in HIGH else "probable" if row in PROBABLE else "ambiguous"
        action = ACTION.get(row, f"Review Box {box}, then compare independently dated military, institutional or directory evidence before assigning employment.")
        updates.append(dict(person_id=pid, identity_status=confidence, identity_evidence=MATCH.get(row, private_match if row in ARMY else note),
                            research_status=STATUS_OVERRIDE.get(row, STATUS[code]), manual_review_required=confidence != "high_confidence",
                            archival_review_priority="high", next_action=action, name_variants=[VARIANTS[row]] if row in {28, 32} else None))
        checked = {5: 2, 6: 4, 9: 3, 13: 2, 18: 3, 19: 2, 21: 2, 28: 3, 30: 4, 32: 2, 33: 5, 39: 5}
        rejected = {3, 5, 7, 9, 12, 14, 18, 19, 20, 21, 27, 39, 41, 42, 43}
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index PDF p. 168/{row}: "{name}" with OSS, 1940–44 role, occupation, and augmented name terms: {VARIANTS.get(row, name)}.',
                             query_variant_type="exact_name_wartime_occupation_and_archival_review",
                             started_at=DATE + "T03:46:00-05:00", completed_at=DATE + "T03:55:55-05:00",
                             outcome="source_reviewed", sources_reviewed=checked.get(row, 4 if row in ARMY else 1),
                             candidate_sources_rejected=int(row in rejected), rejection_reasons=note if row in rejected else None,
                             research_notes=note, next_action=action, attempt_number=16 if row == 9 else 1,
                             research_agent_version="before-oss-b1078-page168-v1"))
    return dict(bundle_version="batch-1078-page168-v1", reviewer="Before OSS page 168 reviewer",
                sources=source_rows(), organizations=organizations, affiliations=affiliations, claims=claims,
                person_updates=updates, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build_bundle()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        for row, (cid, *_data) in ARMY.items():
            writer.writerow(("candidate_match", cid, "accepted", MATCH.get(row, "Exact name and nonshared protected field agree."),
                             "Before OSS page 168 reviewer", "army-page168-v1"))
        writer.writerow(("candidate_match", "f9d2227a-d136-5dc2-b6b2-dc7eeffbc99f", "conflicting", ROWS[41][4],
                         "Before OSS page 168 reviewer", "army-page168-v1"))
