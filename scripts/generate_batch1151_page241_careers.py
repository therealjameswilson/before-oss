"""Trade, institutional, and military evidence for five page 241 files."""
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1151-p241-careers-"
OUT = ROOT / "research/evidence-page241-careers_batch-1151_2026-11-30.json"
H = "high_confidence"
D = "D_correlative_or_secondary"
PEOPLE = {
    "karkalas": (21, 391, "fb0ad02a-47e2-50e8-8aba-9fb428da1720", "Arthur A. Karkalas"),
    "karlow": (24, 391, "e38e6ffa-9f20-5a79-9cac-e61177c587d3", "Serge P. Karlow"),
    "karakitsos": (4, 391, "bff9e3ac-da93-591c-8494-113fb927482f", "George C. Karakitsos"),
    "karsakov": (34, 392, "f722e55b-9b3d-52b3-830d-6cf59aa54002", "Leonard Karsakov"),
    "kashitani": (46, 392, "6edd2493-9369-5cc8-ac49-5c28fcb3c214", "Junro Kashitani"),
}
MATCH = {
    "karkalas": (
        "The Box 391 name and 1st Lieutenant rank agree with an uncommon exact full name and early-war grade in the contemporary Ahepan. "
        "Carnegie Tech and AHEPA independently identify the Signal Corps officer by his engineering employer in Pittsburgh. "
        "The index does not give a protected field for independent number comparison."
    ),
    "karlow": (
        "The Box 391 surname, first name, middle initial and lieutenant grade agree with the Naval Postgraduate School library's account of "
        "Lt. Serge Peter Karlow as an OSS veteran. Karlow signed the official 1947 report memorandum with his full name, which also appears in "
        "the 1940 Swarthmore fraternity record. Swarthmore's bulletin independently prints his letter as S. Peter Karlow '41."
    ),
    "karakitsos": (
        "The index, November 1941 Army entry and original Group VI roster agree on the distinctive full name with middle initial "
        "and exact nonshared protected field. The Army entry and later roster record different grades at different times; "
        "the later roster proves wartime identity, not the first OSS date."
    ),
    "karsakov": (
        "The rare exact name and wartime officer grade are supported by an OSS letter identified in an NPS study. "
        "Separately, a 1941 poster credits a Leonard Karsakov. No personnel or civilian document examined connects the officer "
        "to the artist apart from the uncommon name. Keep the creative-work lead private pending corroboration."
    ),
    "kashitani": (
        "Church history, a city survey and wartime Manzanar records document a minister with the exact uncommon first and last names. "
        "The OSS index gives those names but no grade, protected field or extra identifier. "
        "The sources reviewed do not link the minister to Box 392 or explain the purpose of that personnel file."
    ),
}
ACTION = {
    "karkalas": "Check Box 391, Army reserve and active-duty orders, and West Penn personnel records to date the leave and identify the first OSS assignment.",
    "karlow": "Check Box 391 and Navy appointment and reporting orders to determine whether OSS and the Navy began together and whether a prior Navy duty existed.",
    "karakitsos": "Check Box 391's prior-employer declaration and 1941–44 Army orders. Seek a signed hospitality work record, not just a namesake business listing.",
    "karsakov": "Compare Box 392's signed civilian work history with credit, contract, or payroll records. Verify the 1945 OSS letter in Entry 136 and the first OSS date.",
    "kashitani": "Read Box 392 for an independent middle name, institutional clue, contemporaneous service evidence, or an administrative-only link before assigning the pastorate.",
}
# These fields are copied into the public profile. Keep candidate detail only in
# withheld claims and the private research-attempt log.
PUBLIC_UNRESOLVED = {
    "karsakov": (
        "The wartime officer's name and rank are corroborated by an archival reference. No pre-OSS occupation or employer has been securely linked.",
        "Review the indexed personnel file to verify civilian work and the first OSS posting.",
    ),
    "kashitani": (
        "The index gives a name but no grade or independent identifier. No civilian employment or OSS assignment has been securely established.",
        "Review the indexed personnel file before assigning a civilian affiliation.",
    ),
}


def build():
    def src(tag, *args, **extra):
        return dict(source(P + tag, *args), **extra, access_date=DATE)

    idx, army, tech, codes = official()
    docs = [
        dict(idx, key=P+"index", access_date=DATE, stable_url=idx["stable_url"].split("#")[0]+"#page=241",
             locator="Printed p. 241; row-level locators in claim links", archival_identifier="RG 226, Entry A1-224, Boxes 391–392"),
        dict(army, key=P+"army", access_date=DATE, locator="November 19, 1941 entry for George C. Karakitsos; protected field omitted"),
        dict(tech, key=P+"tech", access_date=DATE, locator="PDF images 44–46: entry date, grade and civilian occupation"),
        dict(codes, key=P+"codes", access_date=DATE, locator="PDF image 171: civilian group 0-71, hotel and restaurant managers"),
        src("cmu", "https://iiif.library.cmu.edu/file/ALU_1952_038_002_12001952/ALU_1952_038_002_12001952.pdf",
            "Alumnus of Carnegie Institute of Technology, December 1952", None, "Carnegie Institute of Technology; Carnegie Mellon University Libraries",
            "1952-12", "Printed p. 15, Arthur A. Karkalas under class of 1923", B),
        src("ahepa74", "https://ahepahistory.org/AHEPA-Magazines/1974-Ahepa-Magazines-Opt.pdf",
            "Arthur A. Karkalas", None, "The Ahepan, Order of AHEPA",
            "1974", "March–April–May issue, printed p. 14; West Penn Power and call to active duty", B),
        src("ahepa42", "https://ahepahistory.org/AHEPA-Magazines/1942-Ahepa-Magazines-Opt.pdf",
            "Lieut. Arthur A. Karkalas", None, "The Ahepan, Order of AHEPA",
            "1942", "July–August issue, printed p. 27; Reserve call-up, Army grade and sequence of postings", C),
        src("karl-report", "https://www.cia.gov/readingroom/docs/WAR%20REPORT%2C%20OFFICE%20OF%20STR%5B15825608%5D.pdf",
            "War Report, Office of Strategic Services: transmittal memorandum", "Serge Peter Karlow",
            "War Department, Strategic Services Unit; CIA Reading Room", "1947-09-05",
            "Transmittal memorandum to Director, SSU; signature and typed name", A, document_number="C00168776"),
        src("karl-nps", "https://nps.edu/documents/10180/115951300/Update%2BNPS%2BMarch%2B2020.pdf/82a7d581-6ba6-0120-b9bc-d9e117f25cc0",
            "Historical Highlights: The INTELL collection donor", "Dudley Knox Library", "Naval Postgraduate School",
            "2020-03", "Historical Highlights box, Lt. Serge Peter Karlow and the OSS War Report", B),
        src("karl-scroll", "https://www.phideltathetaarchive.com/wp-content/uploads/2012/04/1940-41_vol65_no1-5.pdf",
            "The Scroll of Phi Delta Theta, November 1940", None, "Phi Delta Theta",
            "1940-11", "Printed pp. 114–115, continuation of Pennsylvania Kappa, Swarthmore College", C),
        src("karl-scroll46", "https://www.phideltathetaarchive.com/wp-content/uploads/2012/04/1945-46_vol70_no1-5.pdf",
            "The Scroll of Phi Delta Theta, March 1946", None, "Phi Delta Theta",
            "1946-03", "Printed p. 277; Lt. Cmdr. Peter Karlow, Swarthmore '41; reported wartime service", C),
        src("karl-swart", "https://www.swarthmore.edu/bulletin/archive/wp/wp-content/archived_issues_pdf/Bulletin_1997_12.pdf",
            "Swarthmore College Bulletin, December 1997: letters", "S. Peter Karlow",
            "Swarthmore College", "1997-12", "Printed p. 2; letter signed S. Peter Karlow '41", B),
        src("karl-post", "https://www.washingtonpost.com/archive/local/2005/11/08/cia-officer-serge-peter-karlow-84/e25ba722-6d1f-4656-ba9f-d94af768ec78/",
            "CIA Officer Serge 'Peter' Karlow, 84", "Louie Estrada", "The Washington Post", "2005-11",
            "Paragraph on Swarthmore, wartime OSS and Navy service", C),
        src("karl-wise", "https://openlibrary.org/books/OL1567551M/Molehunt",
            "Molehunt: The Secret Search for Traitors That Shattered the CIA", "David Wise", "Random House",
            "1992", "Passage beginning 'Peter Karlow had not intended'; interview-based account of the Navy commission and early OSS", C,
            archival_identifier="ISBN 0-394-58514-3"),
        src("greek", "https://www.elia.org.gr/userfiles/pdf_archieve/1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C%20Train%20Sabotage%2C%20Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf",
            "Group VI personnel roster", "Office of Strategic Services", "NARA RG 226, digitized by ELIA", "1944",
            "Group VI named personnel roster, George C. Karakitsos; host estimates folder date", A,
            archival_identifier="RG 226, Entry 99, Box 45, Folder 5"),
        src("art-oss", "https://www.nps.gov/parkhistory/online_books/oss/chap10.pdf",
            "OSS Training in the National Parks and Service Abroad in World War II, chapter 10", "John Whiteclay Chambers II",
            "National Park Service", "2008", "Note 106: reference to Lt. Leonard Karsakov's January 9, 1945 OSS authorization", B,
            archival_identifier="Cited record: RG 226, Entry 136, Box 153, Folder 1658"),
        src("art-loc", "https://www.loc.gov/pictures/item/96502760/", "U.S. public health poster attributed to Karsakov",
            "Leonard Karsakov", "Library of Congress, Prints and Photographs Division", "1941",
            "Creator, approximate date and reproduction metadata; color film copy cph.3g04259", A),
        src("art-nyhs", "https://findingaids.library.nyu.edu/nyhs/pr055_poster_collection/all/",
            "New-York Historical Society poster collection: U.S. Public Health Service posters",
            "New-York Historical Society", "New-York Historical Society; NYU Special Collections Finding Aids", None,
            "World War II posters, U.S. Public Health Service item descriptions with Karsakov credits", B,
            archival_identifier="New-York Historical Society, PR 055"),
        src("church", "https://www.jahssd.org/wp-content/uploads/2022/01/AC-16-Japanese-Christian-Church-Collection.pdf",
            "Japanese Christian Church Collection", "Katrina Limson", "Japanese American Historical Society of San Diego",
            "2021", "Page 1, historical note: Junro Kashitani as a ministerial student in 1923", B,
            archival_identifier="AC 16"),
        src("phoenix", "https://www.phoenix.gov/content/dam/phoenix/pddsite/documents/hp/pdd_hp_pdf_00212.pdf",
            "Asian American Historic Property Survey", None, "City of Phoenix", None,
            "Printed p. 55, Figure 19 caption: 1932–1936 first pastorate at the Japanese Free Methodist Church", B),
        src("wra", "https://digicoll.lib.berkeley.edu/record/174297/files/cubanc_35_1_00261468ta.pdf",
            "Manzanar occupational listing, May 6, 1943", None, "The Bancroft Library, University of California, Berkeley",
            "1943-05-06", "Page 4, Junro Amos Kashitani entry; use name, field of study and role only", A),
    ]
    orgs = [
        dict(key=P+"west-penn", canonical_name="West Penn Power Company", historical_name="West Penn Power Co.",
             aliases=["West Penn Power Co."], organization_type="electric utility", sector="business_and_industry",
             city="Pittsburgh", state_or_region="Pennsylvania", country="United States",
             normalization_notes="Historical employer named in both institutional accounts. Not an oil company or a modern successor."),
        dict(key=P+"signal", organization_id="37fe0e48-9745-5a0a-8e04-6be9bc7c5c91",
             canonical_name="United States Army Signal Corps", historical_name="United States Army Signal Corps",
             organization_type="military branch", sector="military", country="United States"),
        dict(key=P+"swarthmore", organization_id="fb0648df-23c8-5fd9-bd9e-4491ce8ecf13",
             canonical_name="Swarthmore College", historical_name="Swarthmore College", organization_type="college",
             sector="academia_and_research", city="Swarthmore", state_or_region="Pennsylvania", country="United States"),
        dict(key=P+"navy", organization_id="3960fa8e-a551-56cf-8305-b2b9e4961b9d",
             canonical_name="United States Navy", historical_name="United States Navy",
             organization_type="military service", sector="military", country="United States"),
    ]
    aff, claims, updates, attempts = [], [], [], []

    def claim(person, tag, kind, statement, time, confidence, quality, evidence, organization=None,
              wording=None, relation=None, role=None, start=None, precision=None, basis="documented_prewar"):
        row, box, pid, name = PEOPLE[person]
        key = P + tag
        visibility = {"high":"published", "medium":"publish_qualified", "low":"withheld_low_confidence"}[confidence]
        if relation:
            aff.append(dict(key=key, person_id=pid, organization_key=P+organization if organization else None,
                            organization_name_as_found=wording, relationship_type=relation, role_title=role,
                            employer_name_status="named" if relation=="employment" else None,
                            start_date=start, date_precision=precision, last_civilian_pre_service=kind=="last_civilian_pre_service",
                            pre_oss_temporal_basis=basis, identity_confidence=H, claim_confidence=confidence,
                            source_quality=quality, publication_status=visibility, research_notes=time))
        claims.append(dict(key=key+"-claim", person_id=pid, affiliation_key=key if relation else None,
                           claim_type=kind, claim_text=statement, evidence_paraphrase=statement,
                           identity_match_assessment=MATCH[person], match_notes=MATCH[person], temporal_assessment=time,
                           source_quality=quality, claim_confidence=confidence, publication_status=visibility,
                           sources=[dict(source_key=P+"index", support_type="context_only",
                                         locator_override=f"Printed p. 241, row {row}, Box {box}; {name}"),
                                    *[dict(source_key=P+s, support_type=t) for s,t in evidence]]))

    support, context = "supports", "context_only"
    claim("karkalas", "power", "last_civilian_pre_service",
          "Arthur A. Karkalas worked as an electrical engineer for West Penn Power Co. in Pittsburgh before active Army service.",
          "Both institutional accounts identify the employer. The 1952 alumni note dates Army entry to 1941; "
          "the 1974 AHEPA profile ends this employment at the January 1942 call to active duty. The July–August 1942 contemporary "
          "report describes a call-up from the Reserve about six months earlier. No precise employment end date or Army-to-OSS transfer is asserted.",
          "high", B, (("cmu",support),("ahepa74",support),("ahepa42",context)),
          "west-penn","West Penn Power Co.","employment","Electrical engineer",precision="Before active duty; reported transition 1941 or January 1942")
    claim("karkalas", "signal-rel", "other_pre_oss_affiliation",
          "A 1942 report identifies Karkalas as a first lieutenant called from the Army Signal Corps Reserve to active duty.",
          "The report sequences Fort Monmouth, Harvard and MIT after activation. These are military duty locations, not educational or payroll claims. "
          "Neither the dated OSS posting order nor the last pre-OSS duty is available.",
          "medium", C, (("ahepa42",support),("ahepa74",support),("cmu",context)),
          "signal","Signal Corps, U.S.A.","military_assignment","First lieutenant, Signal Corps",
          precision="Active-duty sequence reported in July–August 1942",basis="temporal_relation_uncertain")
    claim("karlow", "student", "other_pre_oss_affiliation",
          "Serge Peter Karlow attended Swarthmore College before wartime service and is listed with the class of 1941.",
          "The November 1940 chapter list places him at Swarthmore; the college bulletin prints his class as 1941. These sources document attendance and "
          "class affiliation; no exact degree conferral date or paid Swarthmore position is asserted.",
          "high", C, (("karl-scroll",support),("karl-swart",support),("karl-scroll46",support),("karl-post",context),
                      ("karl-report",context),("karl-nps",context)),
          "swarthmore","Swarthmore College","student","Undergraduate student",precision="Documented in November 1940; class of 1941")
    claim("karlow", "navy-entry", "other_pre_oss_affiliation",
          "Karlow entered wartime U.S. Navy service. A retrospective account dates his ensign commission and OSS assignment to July 1942.",
          "The wartime Navy grade is supported in a contemporary alumni notice and the obituary discusses Navy and OSS service. "
          "The July 1942 date is reported in one retrospective account; neither separate orders nor an intervening pre-OSS assignment were found.",
          "medium", C, (("karl-wise",support),("karl-scroll46",support),("karl-post",support),("karl-nps",context)),
          "navy","U.S. Navy","military_assignment","Ensign at entry (reported)",precision="July 1942 reported; original orders not examined",
          basis="temporal_relation_uncertain")
    claim("karakitsos", "hospitality-code", "occupation",
          "George C. Karakitsos's November 1941 Army entry records the civilian occupation class for hotel and restaurant managers.",
          "The entry predates the OSS. The single classification cannot distinguish a hotel from a restaurant or name a business. "
          "It does not establish ownership, a later job, or the date and route of his OSS assignment.",
          "high", A, (("army",support),("codes",support),("tech",context),("greek",context)),
          relation="unknown",role="Hotel or restaurant manager (civilian occupation code)",
          precision="Occupation reported at November 19, 1941 Army entry; actual employment dates unknown")
    claim("karsakov", "poster-candidate", "occupation",
          "A possible pre-OSS lead is a graphic artist named Leonard Karsakov with a 1941 poster credit.",
          "The estimated date precedes the OSS, but no source connects the artist to the OSS officer or establishes payroll employment. "
          "Print sponsorship and a creator credit do not make a government agency his employer.",
          "low", D, (("art-loc",support),("art-nyhs",support),("art-oss",context)))
    claim("kashitani", "minister-candidate", "identity",
          "Records for a minister with this name are promising, but the minister has not been identified as the person filed in Box 392.",
          "The 1932–36 Phoenix pastorate is dated for the minister, not for the OSS profile; the 1943 wartime listing is not an OSS or paid-employment record.",
          "low", D, (("church",support),("phoenix",support),("wra",support)))

    reviews = (
        ("karkalas", H, "verified_employer_found", "medium", "AHEPA notices, Carnegie Tech class record and Army reserve chronology",
         ("cmu","ahepa74","ahepa42"), "No final OSS predecessor unit is identified. The 1941 and January 1942 transitions are not reconciled by assumption."),
        ("karlow", H, "requires_archival_review", "medium", "1940 and 1946 chapter journal, Swarthmore Bulletin, official versions of the OSS history and Navy chronology",
         ("karl-report","karl-nps","karl-scroll","karl-scroll46","karl-swart","karl-post","karl-wise"),
         "Class designation is not used as an exact degree date or employer. Monsanto is explicitly postwar. No separate pre-OSS Navy duty is proven."),
        ("karakitsos", H, "occupation_only_found", "high", "Original OSS Group VI roster, exact Army comparison and Army occupation manual; 1940–41 workplace",
         ("army","tech","codes","greek"), "The Group VI roster is not proof of the previous Army unit. The occupation code cannot establish a hotel, restaurant or owner."),
        ("karsakov", H, "needs_identity_review", "high", "NPS archival citation, Library of Congress poster credit and New-York Historical Society finding aid",
         ("art-oss","art-loc","art-nyhs"), "The OSS officer is documented, but connecting the credited artist and officer requires corroboration. Sponsorship is not payroll."),
        ("kashitani", "probable", "needs_identity_review", "high", "Church and city histories, 1943 Manzanar records, exact name and Junro Amos variant in NARA and CIA discovery",
         ("church","phoenix","wra"), "The minister is not securely tied to the index; no clergy role, government service or employment is attributed to the OSS profile."),
    )
    for key, identity, status, priority, query, docs_read, rejection in reviews:
        row, box, pid, name = PEOPLE[key]
        implied_category = dict(commissioned_officer=True, personnel_category="commissioned_naval_officer",
                                name_variants=["Serge Peter Karlow", "S. Peter Karlow", "Peter Karlow"]) if key=="karlow" else {}
        if key=="karkalas":
            implied_category.update(commissioned_officer=True, personnel_category="commissioned_army_officer")
        if key=="karakitsos":
            implied_category.update(commissioned_officer=False, personnel_category="enlisted_army_personnel")
        public_match, public_action = PUBLIC_UNRESOLVED.get(key, (MATCH[key], ACTION[key]))
        updates.append(dict(person_id=pid, identity_status=identity, identity_evidence=public_match, manual_review_required=True,
                            research_status=status, archival_review_priority=priority, next_action=public_action, **implied_category))
        attempts.append(dict(key=P+key+"-review", person_id=pid, source_adapter="manual_primary_source_review", attempt_number=2,
                             started_at=DATE+"T10:59:00-05:00", completed_at=DATE+"T11:05:45-05:00",
                             query_text=f"Printed p. 241/{row}, Box {box}; {name}. {query}.",
                             query_variant_type="institutional_or_protected_field_comparison",outcome="source_reviewed",
                             sources_reviewed=len(docs_read)+1, rejection_reasons=rejection, research_notes=MATCH[key],
                             next_action=ACTION[key], research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS archival reviewer",sources=docs,
                organizations=orgs,affiliations=aff,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
