"""Finish individualized page 277 reviews with bounded, separately cited histories."""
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

P = "b1187-p277-close-"
OUT = ROOT / "research/evidence-page277-closeout_batch-1187_2026-12-01.json"
REVIEWER = "Before OSS: wartime testimony, international biographical sources, and separate dossiers"
I, R, O = "needs_identity_review", "requires_archival_review", "occupation_only_found"

# Original name, literal Army name and middle counts (None means outside scope),
# outcome, lookup focus, case-specific decision and next document.
REVIEWS = {
    1: ("Henry J Lichtenberger",(2,1),O,"Henry J. Lichtenberger; OSS Board entry, Signal Corps training and civilian trade",
        "The 1944 OSS board names Henry J. and matches his protected field after normalizing its presentation. Its reported earlier service and the Signal OCS roster further corroborate Henry. The board describes him as a second lieutenant then; no date for the first-lieutenant grade in the index is inferred. The separately filed Harry remains unresolved.",
        "Find the signed commissioning and transfer dates and the name of his civilian electrical employer."),
    3: ("Carolyn Lichtenwanger",(0,0),R,"Carolyn Lichtenwanger; civilian grade and earlier work; music archive",
        "The music catalog credits Carolyn with editing in 1976, not before OSS. Neither a later publishing credit nor another Lichtenwanger's earlier library career supplies her prior employer.",
        "Verify complete signed maiden or earlier names where documented and seek her own dated appointment or work record."),
    4: ("Ignas Lichtig",(0,0),I,"Ignas Lichtig / Ignaz Lichtig; refugee career and prewar publication",
        "An Ignaz Lichtig publication is a possible spelling lead, not proof that the indexed P-1 person used the alternate name or had a particular publisher as employer.",
        "Check the signed spelling, dated civilian work, locality and first hiring office."),
    5: ("Betty Jean Lichtweis",None,R,"Betty Jean Lichtweis / Betty Lichtweis; compound given name and earlier civil work",
        "The printed compound name is outside the single-given-name Army check, not a nonhit. Civilian name or surname variants do not establish a period prior workplace tied to the signed OSS file.",
        "Verify both given names, surname spelling and first appointment before adopting a dated job."),
    6: ("Jaques Lidji",(0,0),I,"Jaques Lidji / Jacques Lidji / Leon Jacques Lidji; federal wartime service and earlier work",
        "A congressional report contains Leon Jacques Lidji's signed account of US Army service during WWII, but not an OSS assignment or dates that link him to this civilian-grade filing. Other Lidji family members' jobs are not assigned to him.",
        "Verify the spelling and additional given name, dated Army orders, civilian appointment and earlier work."),
    7: ("* Lieb",None,I,"Lieb, captain; original asterisk instead of a given name",
        "The printed given name is an asterisk; the literal matcher cannot test it. No rank-only wartime Lieb entry supplies a defensible full name or earlier workplace.",
        "Read the signed first name, nationality or branch where documented, commission and earlier occupation."),
    9: ("Herbert Liebenson",(1,0),I,"Herbert Liebenson; military and period civilian searches",
        "One literal Army name has no middle in the original for comparison. No independently dated employment evidence or second wartime identifier links that candidate.",
        "Find complete signed name, first unit or employer and locality before linking the Army entry."),
    10: ("Norma A Lieber",(0,0),R,"Norma A. Lieber; civilian wartime service and earlier employment",
         "No literal Army candidate. Neither a later notice nor a shared surname identifies a prior workplace for the CAF-5 filing.",
         "Check the complete A., first hiring office, locality and dated work history."),
    11: ("Charles Lieberfarb",(2,0),I,"Charles Lieberfarb; lieutenant, protected field and earlier employment",
         "The exact comparison returned no candidate. Two literal Army names lack printed middle information; name alone cannot assign a commission or an earlier job.",
         "Compare the signed full name, officer field type, first commission and prior employer."),
    12: ("Robert M Lieberger",(0,0),I,"Robert M. Lieberger / Robert M. Leiberger; cross-page source pair",
         "The Robert M. Leiberger filing on page 271 differs in spelling and supporting field. Its laboratory category does not transfer to this separate Lieberger filing.",
         "Compare the signed surnames, fields, appointments and actual prior occupations before making any identity link."),
    13: ("Alexander Lieberman",(0,0),I,"Alexander Lieberman / Alexander Liberman; publications and earlier wartime work",
         "The padded short-field and literal Army checks returned no candidate. The editorial career of differently spelled Alexander Liberman cannot be applied without an independently corroborated wartime link.",
         "Read complete signed name, historical spelling and first duty; check the actual editorial or other work history."),
    15: ("Herman W Liebert",(0,0),O,"Herman Wardwell Liebert; journalism, Yale and World War II OSS economics",
         "Yale's collection guide gives the exact expanded middle name and 1933 class year. The Independent independently describes the same scholar's prewar newspaper work and identifies his OSS economics branch work. The Kent finding aid supplies additional wartime context, not a named newspaper.",
         "Find the P-6 appointment and signed work history or period bylines to name the newspaper and date the OSS entry."),
    17: ("Paul F Lienau",(0,0),R,"Paul F. Lienau; civilian grade and dated earlier work",
         "No literal Army hit. Later or broader Paul Lienau records cannot date an earlier workplace independently for the indexed F.",
         "Verify full F., wartime civilian office and dated local employer."),
    18: ("Francis R Lietterle",(0,0),I,"Francis R. Lietterle / Frank Lietterle; name variants, official archives and civilian work",
         "No literal Army match. Wartime and later archival results did not securely identify the full R. plus a dated earlier job.",
         "Recover signed names, earliest wartime appointment and locality; compare a separate prewar directory."),
    19: ("Burton B Lifschultz",(0,0),"verified_employer_found","Burton B. Lifschultz; direct OSS testimony, University of Chicago and military chronology",
         "The wartime OSS testimony corroborates the exact initialized name, captain grade and protected officer field when normalized to the same presentation. It directly answers the previous civilian-work question. The university's separate anthropology collection confirms field and name, not appointment dates.",
         "Find departmental appointment and teaching dates, and a duty order showing what preceded the December 1943 OSS assignment."),
    20: ("Murray H Lifshitz",(3,1),I,"Murray H. Lifshitz / Lifshitz; first appointment and earlier employer",
         "One of three literal Army entries agrees on H.; no independent marker ties it to this filing and an earlier workplace. The nearby Lifschultz testimony names a different person.",
         "Verify the full H., signed surname, locality and first duty before assigning a candidate."),
    21: ("Arthur J Liggio",(0,0),I,"Arthur J. Liggio; exact field, enlisted rank and pre-service work",
         "No exact or literal Army result. Wartime and later roster leads did not establish a matching signature, first unit or named earlier workplace.",
         "Check the signed field and complete J. and establish the earliest military unit and work chronology."),
    25: ("Wilma R Ligon",(1,0),R,"Wilma R. Ligon; civilian CAF-2 grade and early employment",
         "The one literal Army name does not agree on R. Later and incomplete civilian name leads do not name a dated prior employer for this filing.",
         "Verify full R., first hiring office, locality and a dated earlier-work source."),
    26: ("Frank Likar",(1,0),I,"Frank Likar / Franc Likar; Slovenian OSS history, lieutenant and early work",
         "The Slovenian doctoral history names Frank or Franc Likar in wartime OSS material. It does not give an earlier employer. The same-name 1937 Pennsylvania mining record is chronologically incompatible with wartime service and is not attached. The padded field check was negative.",
         "Match the signed first name, field and commission to the cited OSS folders and seek a dated pre-service work statement."),
    29: ("Aleko E Lilius",(0,0),I,"Aleko E. Lilius; Finnish biographical sources, prewar journalism and early business",
         "Finnish public-broadcast histories identify Aleko Axel August Eugen Lilius, whose published Aleko E. form matches the unusual index name. Source biography and publication evidence establish earlier activities, but do not independently confirm the nature or date of the indexed OSS appointment.",
         "Confirm the signed P-grade appointment, full name and hiring date; find the last documented employer before OSS rather than projecting the early bylines forward."),
    30: ("Sven J Liljestrand",(1,0),I,"Sven J. Liljestrand / Sven Liljestrand; Army corporal and period work",
         "The single literal Army candidate does not corroborate J. No separate dated source verifies the ranked person's early workplace or first unit.",
         "Verify complete J., locality, signed spelling and initial service before attaching a job."),
    31: ("Rolf Lilleby",(0,0),I,"Rolf Lilleby; Norwegian merchant marine archive and wartime employment",
         "No literal Army hit. A same-name Norwegian seafarer register result is a promising lead, but the item was not inspectable in this review and no independent identity marker confirms a vessel, date or employer.",
         "Compare the signed name, locality, dates and any actual merchant service record with the OSS dossier."),
    32: ("Jens Lillelund",(0,0),I,"Jens Lillelund; Danish biography, resistance archive and 1940 civilian sales",
         "The Danish biographical dictionary and national museum archive identify a distinctive name in wartime Danish resistance and training. The Allied index context is compatible, but the sources do not attest to the printed LT grade or a formal OSS appointment.",
         "Check the signed Allied rank and liaison file, and locate a company directory or appointment that names the 1940 employer."),
    33: ("John E Lilley",(24,1),I,"John E. Lilley; service, civilian work and surname variants",
         "One of 24 literal Army names agrees with E. An initialized common name does not supply the wartime assignment and independent earlier workplace needed for this filing.",
         "Verify complete E., first duty, locality and a separately dated employment record."),
    34: ("Margaret Lilley",(0,0),I,"Margaret Lilley; CIV filing in Box 453 and earlier work",
         "This civilian grade distinguishes it in the index from the ungraded Margaret Lilley original. No literal Army name or independent civilian appointment proves either a common identity or a prior job.",
         "Compare both signed names, first appointments and early work before using a joint history."),
    35: ("Margaret Lilley",(0,0),I,"Margaret Lilley; ungraded Box 453 filing and earlier work",
         "The contemporaneous Worcester and other surname searches did not independently identify a dated prior employer for this ungraded record. The separate CIV filing does not supply a prior occupation or a confirmed identity.",
         "Check full signed name and compare grade, field and earliest appointment against the CIV filing separately."),
    36: ("William K Lilley Jr.",(22,0),I,"William K. Lilley Jr. / William Lilley; signed suffix and earlier work",
         "Twenty-two literal names lack a matching K. Surname variants, unrelated naval and other service results do not verify the printed suffix or an earlier employer.",
         "Verify complete K., suffix, first unit or civilian office, and a separate dated marker."),
    39: ("Yuen Y Lim",(0,0),I,"Yuen Y. Lim; spelling and transliteration, official sources and earlier work",
         "No literal Army result. Possible transliterations and the nearby Soo W. Lim records do not corroborate the printed Y., earliest assignment or prior occupation.",
         "Recover the signed name and any documented native-script form; check wartime locality and first duty independently."),
    43: ("Harry G Linburg",(0,0),I,"Harry G. Linburg / Linberg; naval rate notation and civilian work",
         "No literal or padded-field Army match. This is not a Navy search result. The original abbreviated rate and similar-surname leads do not independently date a specific unit or occupation.",
         "Read the original rate, after verifying full G. and signed spelling; obtain dated Navy orders and prior work."),
    44: ("Joseph F Lincoln",(6,0),I,"Joseph F. Lincoln; lieutenant colonel, official wartime service and earlier work",
         "The bounded short-field comparison returned no hit. None of six literal Army names agrees on F., and later government or personnel results cannot identify this original officer’s earlier job.",
         "Verify full F., commissioning papers and original field type with a dated posting and civilian work source."),
    45: ("Richard V Lindabury",(0,0),I,"Richard V. Lindabury; historical local directories, namesakes and wartime record",
         "The club and New Jersey newspaper results do not show which same-name person is in this filing. The ship bearing the name is not employment evidence, and a law career cannot be borrowed from another Richard Lindabury.",
         "Recover the signed complete name, locality and appointment before matching a legal directory or war biography."),
}


def validate(db,comparison,census):
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,277):
        raise ValueError("Recheck the pinned comparison and signed-name review scope.")
    pending = {row for row, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=277 AND p.research_status='not_started'
    """)}
    if pending != REVIEWS.keys():
        raise ValueError("Recheck the page 277 first-review cohort.")
    for row,(_,expected,*_) in REVIEWS.items():
        v = census["counts_by_printed_row"].get(str(row))
        if (None if v is None else (sum(v.values()),v.get("middle_agrees",0))) != expected:
            raise ValueError(f"Recheck literal-name counts at 277/{row}.")
    padded, exact = "seven_digit_zero_padded_lead", "exact_eight_digit"
    expected = {(r,padded,False,0) for r in (13,19,26,43,44)} | {(r,exact,False,0) for r in (1,11,21)}
    if {(r["row"],r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
         for r in comparison["rows"] if r["page"] == 277 and r["row"] in pending} != expected:
        raise ValueError("Recheck the comparison nonhits. It is not a comprehensive officer search.")
    for g,expected in (
        ("p276-277-harry-henry-j-lichtenberger-b620",[(276,46),(277,1)]),
        ("p271-robert-m-leiberger-lieberger-b620",[(271,43),(277,12)]),
        ("p277-margaret-lilley-b620",[(277,34),(277,35)]),
    ):
        rows = db.execute("""
            SELECT s.source_page,s.source_row_number,l.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE p.possible_duplicate_group=? ORDER BY 1,2
        """,(g,)).fetchall()
        if [r[:2] for r in rows] != expected or len({r[2] for r in rows}) != 2:
            raise ValueError(f"Recheck separate original filings {g}.")


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate(db,comparison,census)
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=277",
             archival_identifier="RG 226, Entry A1-224, Boxes 452–453",locator="Printed p. 277; protected fields withheld"),
        dict(idx,key=P+"index-271",stable_url=idx["stable_url"]+"#page=271",
             locator="Printed p. 271/43: Robert M. Leiberger, separate source record"),
        dict(idx,key=P+"index-276",stable_url=idx["stable_url"]+"#page=276",
             locator="Printed p. 276/46: Harry J. Lichtenberger, separate source record"),
        dict(army,key=P+"army",locator="Single-given-name census, three exact and five padded comparison nonhits"),
        dict(source(P+"hoover-h","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full#page=46",
                    "Office of Strategic Services board proceedings: Henry J. Lichtenberger",
                    "Office of Strategic Services","Hoover Institution Library & Archives","1944",
                    "PDF image 46, witness X: civilian electrical work, May 1942 Army entry, January 1943 commission and August 1943 OSS assignment",A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9; Hoover digital file 331573"),
        dict(source(P+"hoover-b","https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=42",
                    "Office of Strategic Services board interview: Burton B. Lifschultz",
                    "Office of Strategic Services","Hoover Institution Library & Archives","1944",
                    "PDF images 41–42, witness XXXV, printed pp. 39–40: civilian employment, July 1942 Army entry and December 1943 OSS entry",A),
             archival_identifier="Hoover digital file 331585, Goodfellow collection"),
        source(P+"ocs","https://www.armysignalocs.com/archived/ww2/43_14.html",
               "World War II Signal OCS — Class 43-14",None,"Army Signal OCS historical roster",None,
               "Roster name entry: Henry J. Lichtenberger",C),
        source(P+"chicago","https://www.lib.uchicago.edu/ead/rlg/ICU.SPCL.ANTHRODEPT.pdf#page=124",
               "Guide to the University of Chicago Department of Anthropology Records 1929–1997",None,
               "University of Chicago Library",None,"PDF image 124; Burton B. Lifschultz, correspondence dated 1941–1946",B),
        source(P+"music","https://www.ripm.org/pdf/Introductions/MMUintroEnglish.pdf",
               "Modern Music (1924–1946): introduction",None,"RIPM Consortium","2003",
               "First page, note 4: editorial credit for Carolyn Lichtenwanger in 1976, not a prewar role",C),
        source(P+"lidji","https://www.govinfo.gov/content/pkg/SERIALSET-12078_00_00-012-1362-0000/pdf/SERIALSET-12078_00_00-012-1362-0000.pdf#page=5",
               "Isaac Lidji, Henry Isaac Lidji, and Sylvio Isaac Gattegno",None,"U.S. Congress (GovInfo digital copy)",None,
               "Printed p. 5: Leon Jacques Lidji's declaration of WWII Army service; no joining date or earlier occupation",A),
        dict(source(P+"yale","https://ead-pdfs.library.yale.edu/630.pdf#page=7",
                    "Guide to the Herman W. Liebert Manuscript Collection",None,"Beinecke Rare Book & Manuscript Library, Yale University",None,
                    "Printed p. 7, full name and Yale Class of 1933",B),archival_identifier="Beinecke Liebert Manuscript Collection"),
        source(P+"kent","https://ead-pdfs.library.yale.edu/4475.pdf#page=6",
               "Guide to the Sherman Kent Papers",None,"Yale University Library",None,
               "PDF image 6, commentary on Kent’s colleagues in intelligence work, including Herman Liebert",B),
        source(P+"bell","https://www.independent.co.uk/news/people/h-w-liebert-obituaries-1610615.html",
               "H. W. Liebert Obituaries","Alan Bell","The Independent","1995-03-10",
               "Biographical paragraph on Yale graduation, prewar newspaper career and OSS economics work",C),
        source(P+"torkar","https://www.dlib.si/details/URN%3ANBN%3ASI%3ADOC-WQ6DMHJB",
               "Ozadje delovanja misij ameriške obveščevalne službe OSS v Sloveniji","Blaž Torkar",
               "University of Primorska (Digital Library of Slovenia)",None,
               "Dissertation discussion of personnel; Frank Likar and note 468. An OSS listing does not name his prior employer.",C),
        source(P+"mine","https://www.phmc.state.pa.us/bah/dam/rg/di/r45_MineAccidentRegisters/LsBituminous1933_1972.pdf#page=6",
               "Pennsylvania mine register, bituminous records 1933–1972",None,"Pennsylvania State Archives",None,
               "PDF image 6: chronologically incompatible Frank Likar namesake, not used for this profile",A),
        source(P+"yle-f","https://yle.fi/a/20-119966",
               "Tutkimusmatkailija Aleko Lilius seikkaili sukunsa mustaksi lampaaksi","Sirpa Jegorow",
               "Yle, Elävä arkisto","2014-11-05",
               "Early Helsinki career and the Maailmankansalainen section on prewar newspaper, photo and newsreel work",B),
        source(P+"yle-s","https://yle.fi/a/7-883684","Aleko Lilius – mannen med äventyr i portföljen","Ida Fellman",
               "Svenska Yle","2012-09-17",
               "Informationsruta: expanded name and early A. Lilius Handelshus business, separate from his later firm",B),
        source(P+"denmark","https://biografiskleksikon.lex.dk/Jens_Lillelund","Jens Lillelund","Jørgen Hæstrup",
               "Dansk Biografisk Leksikon",None,"Opening biographical paragraph: 1940 sales manager at an unnamed American firm in Copenhagen",B),
        dict(source(P+"frihed","https://dokreg.natmus.dk/Arkiv.aspx?id=14144","Archive: Jens Lillelund interviews and papers",None,
                    "National Museum of Denmark, Museum of Danish Resistance",None,
                    "08A-14144: collection guide; participant interview and wartime context, not a company payroll",B),
             archival_identifier="08A-14144"),
    ]
    existing = {
        "army-org":("28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),
        "signal":("37fe0e48-9745-5a0a-8e04-6be9bc7c5c91","United States Army Signal Corps"),
        "uc":("f2c878b0-ee44-573d-ab30-7e4282bc85e5","University of Chicago"),
        "yale-org":("918dedde-f9d1-5db1-8304-5c218a06b9b5","Yale University"),
        "paramount":("e722e41f-715c-5c3c-bdd1-6a3949020453","Paramount News"),
    }
    orgs = [dict(supplied_organization(db,k,*values),key=P+k) for k,values in existing.items()]
    orgs.extend(dict(key=P+k,canonical_name=n,historical_name=n,organization_type=typ,
                     sector=sector,country=country,normalization_notes=note)
                for k,n,typ,sector,country,note in (
                    ("dagens","Dagens Tidning","newspaper","journalism_and_media","Finland",
                     "The Helsinki newspaper named by Yle, not a title merged with another Swedish-language daily."),
                    ("handel","A. Lilius Handelshus","trading house","business_and_industry","Finland",
                     "Early business named by Yle; do not conflate with Oy Aleko Lilius Co Ab, founded decades later."),
                    ("illustration","L’Illustration","illustrated periodical","journalism_and_media","France",
                     "A photo contribution does not imply an employment contract."),
                ))
    cases = {}
    refs = {1:("hoover-h","ocs","index-276"),3:("music",),6:("lidji",),12:("index-271",),
            15:("yale","kent","bell"),19:("hoover-b","chicago"),26:("torkar","mine"),
            29:("yle-f","yle-s"),32:("denmark","frihed")}
    work = {
        1: [
            result(None,None,"Electrician in civilian life","employment","confirmed",A,
                   "Earlier civilian work; Army entry recorded as May 1942","documented_prewar",
                   "The OSS board records civilian electrical work for Henry J. Lichtenberger.",
                   "The board does not name a firm, the employment dates, or whether this was independent work.",
                   ("hoover-h",),("ocs",),field="unnamed",last=True),
            result("army-org","Army","Enlisted soldier","military_assignment","confirmed",A,
                   "Army entry in May 1942; first unit unspecified","documented_prewar",
                   "The board dates Lichtenberger’s entry as an enlisted man to May 1942.",
                   "The same entry dates his first known OSS assignment to August 1943. Initial Army unit unstated.",
                   ("hoover-h",),start="1942-05"),
            result("signal","Signal Corps OCS","Officer candidate; commissioned January 1943","military_assignment","confirmed",A,
                   "Commissioned through Signal Corps Officer Candidate School in January 1943","documented_prewar",
                   "The board dates Lichtenberger’s Signal Corps OCS commission to January 1943.",
                   "The roster corroborates the training. The board does not establish his last assignment before August 1943.",
                   ("hoover-h","ocs"),end="1943-01"),
        ],
        15: [
            result(None,None,"Newspaperman","unknown","medium",C,
                   "Prewar; publisher, exact position and dates not specified","documented_prewar",
                   "Alan Bell describes Liebert’s prewar career as newspaper work before wartime OSS service.",
                   "The obituary does not identify a masthead, a firm, a particular appointment, or when the work ended.",
                   ("bell",),("kent",)),
            result("yale-org","Yale","English undergraduate","student","high",B,
                   "Graduated in 1933; enrollment start unknown","documented_prewar",
                   "Yale’s finding aid and Bell’s obituary agree on Liebert’s place in Yale’s Class of 1933.",
                   "A prewar degree does not establish employment by Yale. His later library appointment is outside this claim.",
                   ("yale","bell"),end="1933",location=("New Haven","Connecticut","United States")),
        ],
        19: [
            result("uc","University of Chicago","Instructor in anthropology","employment","confirmed",A,
                   "Civilian work before Army entry on July 19, 1942; dates of appointment unspecified","documented_prewar",
                   "In OSS testimony Lifschultz identified his civilian job as an anthropology instructor at the University of Chicago.",
                   "The university’s archive has related departmental correspondence but the instructor’s formal appointment dates have not been verified.",
                   ("hoover-b",),("chicago",),last=True,field="named",location=("Chicago","Illinois","United States")),
            result("army-org","Army","Signal intelligence assignment","military_assignment","confirmed",A,
                   "Army entry July 19, 1942; OSS entry December 29, 1943","documented_prewar",
                   "Lifschultz dated his Army entry to July 19, 1942 and identified signal intelligence as his initial outfit.",
                   "The testimony names the type of assignment, not the formal unit designation or continuous service in that unit immediately before OSS.",
                   ("hoover-b",),start="1942-07-19"),
        ],
        29: [
            result("dagens","Dagens Tidning","Newspaper journalist","employment","medium",B,
                   "Early Helsinki career, following the 1911 North American trip; exact hiring date unstated","documented_prewar",
                   "Yle identifies Dagens Tidning as the Helsinki newspaper that hired Aleko Lilius in his early career.",
                   "The unusual indexed name matches the published form. The appointment does not establish an OSS start date or immediate predecessor.",
                   ("yle-f",),("yle-s",),field="named",location=("Helsinki",None,"Finland")),
            result("handel","A. Lilius Handelshus","Business proprietor","self_employment","medium",B,
                   "Business active by 1916; bankruptcy filing in 1919","documented_prewar",
                   "Svenska Yle describes Lilius’s early trading business and identifies it as A. Lilius Handelshus.",
                   "This early business is distinct from the company he founded in the 1960s, and is not an immediate affiliation before OSS.",
                   ("yle-s",),("yle-f",),location=("Helsinki",None,"Finland")),
            result(None,None,"Correspondent retained by William Hearst","employment","medium",B,
                   "Early reporting in Mexico, before the China assignment discussed in his 1930-era work","documented_prewar",
                   "Yle says William Hearst hired Lilius to report on events in Mexico.",
                   "The individual commissioning the work is named, but the newspaper or legal employing organization is not.",
                   ("yle-f",),field="unnamed",location=(None,None,"Mexico")),
            result("illustration","L’Illustration","Contributing photographer","professional_affiliation","medium",B,
                   "Reported during the early Mexico assignment; dates not pinned","documented_prewar",
                   "Yle describes Lilius supplying photographs to the French illustrated periodical L’Illustration.",
                   "A reported contribution is not proof of a staff job, paid appointment, or the last civilian role.",
                   ("yle-f",),location=(None,None,"Mexico")),
            result("paramount","Paramount News","Newsreel correspondent","professional_affiliation","medium",B,
                   "China reporting before the 1930 account cited by Yle; exact assignment dates unknown","documented_prewar",
                   "Yle identifies Paramount News as the organization that sent Lilius to report in China.",
                   "The source establishes a reporting assignment but does not identify the contract or an uninterrupted career leading to OSS.",
                   ("yle-f",),location=(None,None,"China")),
        ],
        32: [
            result(None,None,"Sales manager at an unnamed American company","employment","medium",B,
                   "1940 in Copenhagen; employer name and duration not stated","documented_prewar",
                   "Dansk Biografisk Leksikon describes Lillelund as sales manager at an American company in Copenhagen in 1940.",
                   "The named candidate’s civilian work is dated, but the employer and relation to his first OSS contact are not established.",
                   ("denmark",),("frihed",),field="unnamed",location=("Copenhagen",None,"Denmark")),
        ],
    }
    variants = {15:["Herman Wardwell Liebert","Fritz Liebert"],29:["Aleko Axel August Eugen Lilius"]}
    for row,(name,counts,status,query,decision,next_action) in REVIEWS.items():
        box = 452 if row <= 21 else 453
        identity = ("confirmed" if row in {1,19} else "high_confidence" if row==15 else
                    "probable" if row in {6,26,29,32} else "unresolved" if status==R else "ambiguous")
        cases[row] = (name,box,"not_started",0,identity,status,variants.get(row),decision,
                      f"Box {box}: {next_action}",(("army",) if counts is not None else ())+refs.get(row,()),work.get(row,[]))
    b = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=277)
    for citation in b["sources"]:
        citation["access_date"] = "2026-12-01"
    urls = {s["key"][len(P):]:s["stable_url"] for s in docs}
    for attempt in b["research_attempts"]:
        row = int(attempt["key"].rsplit("-",1)[1])
        _,_,_,query,decision,_ = REVIEWS[row]
        attempt.update(query_text=f"Printed p. 277/{row}: {query}; original index and applicable bounded Army check.",
                       query_variant_type="archival_research_and_disambiguation",
                       rejection_reasons=decision)
        if row in refs:
            attempt["research_notes"] += " Reviewed context: " + "; ".join(urls[k] for k in refs[row]) + "."
    return b


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        p.add_argument("--"+option,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args = p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                  args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
