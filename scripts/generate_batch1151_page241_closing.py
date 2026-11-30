"""Individual source reviews for the remaining 22 printed page 241 entries."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1151-p241-close-"
OUT = ROOT / "research/evidence-page241-closing_batch-1151_2026-11-30.json"
R, I = "requires_archival_review", "needs_identity_review"
U, M, Q = "unresolved", "ambiguous", "probable"
D = "D_correlative_or_secondary"

# Withheld alternatives are stored in the individual review. No name-only
# Army observation or incomplete civilian identity enters the employer tally.
SPERO = ("The exact uncommon Spero G. Karahalios name appears in one Rhode Island Army entry and in Artillery OCS class 30-42. "
         "Two Providence directory transcriptions and an original 1940 scan support the civilian spelling and locality. "
         "The original OSS short field did not match an Army record under the optional padding probe, so the civilian linkage remains probable, not confirmed.")
KARAN = ("Grabowski's wartime OSS list prints Stanley T. Karaniewski, with both names and middle initial, in a Yugoslavia footnote. "
         "A neighboring Theodore S. is attached to Fornowski, not to Karaniewski. The book does not supply a pre-OSS job or an independent identifier for the separate Stanley Karan row.")
KARATSIKIS = ("The Greek/US Operational Group memorial lists Constantinos D. Karatsikis; an independent compilation gives T/5 C. D. Karatsikis. "
              "Together they support the distinctive surname, compatible given name and middle initial in the OSS index. Neither establishes what he did before OSS.")
CASES = (
    (1,391,"e5f3d0eb-4850-546e-b004-a4ae68c796be",U,R,
     "Andrew G. Karabatsco, Andrew Karabatsco and Karabetsco as search only; U.S. Army and Greek group roster",
     "Both the exact-field Army comparison and separate Army name scan are negative. The memorial entry for George E. Karabatsos has different given and middle names. Do not normalize those names together.",
     "Compare the signed surname and original field in the file before using a local directory or roster.",("greekmem",)),
    (3,391,"91a76624-747c-508d-ac0c-b2e07271dedb",Q,I,
     "Spero G. Karahalios, Providence city directories, Army entry and Artillery OCS class roster",
     SPERO,
     "Compare the file's original service field and signed chronology. Confirm the last employer before Army activation and the first OSS date.",("prov40","prov41","prov42","ocs","codes","tech")),
    (5,391,"b8f758d8-a173-5197-bf37-ce5cc064ed95",U,R,
     "Georgios Karakizos, George Karakizos, Greek spelling as search only; Greek archives and personnel lists",
     "The unnumbered index row and name scan do not identify a dated career. Neither the George C. Karakitsos row nor similarly spelled Greek roster names establish an alias or the same person.",
     "Confirm Greek spelling, identity and file type in the original jacket before associating any unit or workplace.",("greekmem",)),
    (7,391,"fd1b2f40-73a5-5963-8c4e-37c76d540f34",M,I,
     "Stanley Karan, Stan Karan, separate Stanley T. Karaniewski; military and period newspaper discovery",
     "No compatible Army name entry. The public newspaper evidence supports potential overlap between the surname spellings in a different person's obituary but does not identify this filer or establish a merge.",
     "Pull both named folders distinctly; compare original signatures and corroborating identifiers without assuming a surname change.",("ipn",)),
    (8,391,"db81f5b3-e650-5d6e-abb6-3868a16a4813",Q,R,
     "Stanley T. Karaniewski, Stanley Karaniewski, and war rosters; original printed name and alternate spelling separated",
     KARAN+" The exact-field comparison and the Army name scan give no hit.",
     "Obtain dated Army and OSS assignment orders from the indexed jacket before naming an earlier Army unit or employer.",("ipn",)),
    (12,391,"d8f145e5-1e1d-559e-88b9-1901e0d60ff6",Q,R,
     "Constantino D. Karatsikis and Constantinos D. Karatsikis; Greek roster and memorial",
     KARATSIKIS+" The exact Army field and name search did not turn up an additional record.",
     "Seek the original recruitment and work forms and an original unit roster; do not presume everyone listed came from the same battalion.",("greekmem","greekroll")),
    (14,391,"34eeaec2-1cb7-579d-998c-2b86d7697556",M,I,
     "Raymond E. Karcher, Ray Karcher, Army name and New York wartime roster",
     "The Army name scan gives one E. candidate and one with another initial. No index field ties the matched-initial candidate to the OSS filing; the 1940 New York roster contains other Karchers, not a proven earlier role.",
     "Seek a signed middle name, original branch, and location corroboration before adopting an earlier Army or civilian job.",("nyng",)),
    (16,391,"1eed11ed-2e19-5cfa-aa61-95481cbc6151",U,R,
     "Gregory K. Karekin, Gregory Karekin, alternate name order and Armenian archive discovery",
     "No compatible name in the Army scan. Karekin used as a given or religious name in other sources does not identify this filed surname, verify any nationality, or supply employment.",
     "Verify the signed order and spelling of name parts and any language or organizational clue in the jacket.",("armenian",)),
    (17,391,"ba55b4c5-ebba-5f2a-a67f-93e02c22c268",M,I,
     "E. H. Kares, E H Kares, surname-first forms; stored Chronicling America leads and period directories",
     "The index gives only initials and no grade or comparison field. Five earlier OCR discovery links are not accepted as identity or employment evidence; several scans were not accessible in the page service during review. A Greenville directory names different initials in a restaurant listing.",
     "Confirm the full signed given names and locality. Revisit the five newspaper scans when accessible; don't attribute the restaurant by surname.",("wilmington","karesdir")),
    (19,391,"ef7d1575-5586-5f8b-b594-a07f6c8732a2",U,R,
     "Arthur E. Karinen, Arthur Karinen, Artur as discovery only; Finnish-language and American records",
     "The exact-form Army name scan is negative. Neither a locality called Karinen nor a different given name in Finnish archival listings identifies the OSS filer or proves a service branch.",
     "Resolve the original signed name and country or recruitment location before tracing a civilian role.",()),
    (23,391,"bc0ad332-c6d5-5191-9a44-9f29cd9b8cd8",M,I,
     "Rudolph Karl, Rudolf Karl and separately reversed forms; Waterbury press, Army name scan and 1942 Romanian official gazette",
     "One name-only Army entry has an extra middle initial. The Romanian gazette prints a matching display string in a different military context, and the Waterbury OCR locator did not give verifiable linkage. The sources do not establish the filed person, nationality, or prior affiliation.",
     "Check the signed name order and geographic identifiers; do not merge with a reversed name, an extra-initial Army filer, or the similar display string in the gazette.",("waterbury","romanian")),
    (25,391,"dd40fb6f-116c-509d-a5cd-9245b4826a0d",Q,I,
     "Kenneth T. Karlson, Kenneth Karlson and Carlson only as a discovery spelling; wartime service and occupation",
     "One Army name entry has the matching T. initial, but the printed short field yielded no match with optional leading zero. Nothing independently connects the name-only Army entry or its category to the OSS filing.",
     "Verify the original field and intake identifiers before attributing civilian automotive work or naming a manufacturer.",()),
    (26,392,"21517a84-798d-56ad-aea7-d0dca896fac0",M,I,
     "Mary D. Karlson, Mary Karlson and Carlson separately; wartime press and personnel query",
     "The unnumbered record gives a D. initial. An uninitialed 1945 newspaper mention does not corroborate her identification, position, or a pre-OSS timeframe; the matching-initial Army name scan is negative.",
     "Obtain proof of the full middle name and a recruiting or work location before associating any candidate.",("manchester",)),
    (27,392,"5ca11db1-d1d9-5842-8900-c77012a047b0",U,R,
     "Theresa Karmel, Teresa Karmel and Carmel as separate discovery forms; archives and wartime occupation",
     "No exact Army name lead. Several results use Karmel as a religious term or refer to other personal names; the unnumbered and uninitialed row does not give a locality for an employment match.",
     "Check signed spelling, any documented name changes, and civilian personnel intake before selecting a namesake.",()),
    (31,392,"611f81f7-30a3-5bea-9070-f172fe1a2614",M,I,
     "Joanne P. Karr, Joanne Karr, period census/press and wartime institution discovery",
     "No compatible Army name result. Discovery pages suggest a possible P. expansion but have no independent OSS cross-reference or original work chronology. Later uninitialed notices do not support the name expansion or a 1940s career.",
     "Use signed name, date and recruiting locality from the file before opening original census or institutional evidence.",()),
    (32,392,"985fe9d2-99fe-5079-a67a-1f0a0d72c581",M,I,
     "Major Stephen W. Karr, Stephen Karr, Army candidate comparison and Federal Judicial Center catalog",
     "The printed short field has no padded Army match; the name scan finds W. and another initial. A later Federal Judicial Center catalog names a presenter but does not link to the indexed major or establish prewar legal employment.",
     "Seek original commission and signed intake. Do not change the filed grade or assign law or another occupation from a namesake.",("fjc",)),
    (33,392,"83bfa600-fc4e-5a4f-aac0-786d7732360b",Q,I,
     "Fred J. Karrasch, Frederick J. Karrasch as search only; 1940s schooling and Army records",
     "One Army name entry agrees on J., but no field links it to the OSS filing. Purdue's Fred Karrasch graduated in 1974 and does not establish pre-OSS studies; the Reno student-roster lead has a different initial.",
     "Verify full given and middle names and prior school's locality before using dated institutional records.",("purdue","reno")),
    (37,392,"bd406dc0-1bd5-5605-b57f-331974b0542a",U,R,
     "Fred W. Karsten, Frederick W. Karsten as a discovery variant; period occupation and U.S. Army",
     "The Army name scan has one Fred Karsten with a different initial, not W. Later or differently initialed records do not resolve the unnumbered index filing.",
     "Confirm the handwritten middle name and locale; keep the nearby Herbert filing distinct.",()),
    (38,392,"2164cb28-c36b-5252-8a97-4b7c991a8c6a",U,R,
     "Herbert C. Karsten, Herbert Karsten, Lieutenant Karsten; WWII officer and earlier work",
     "No matching Army name entry was found, and the row has no protected field. Broader wartime officer results include other given names and units. The printed second-lieutenant rank is preserved.",
     "Read the original commission, first post and any civilian application before assigning a military branch or employer.",()),
    (39,392,"04b7b093-f968-58f8-8743-3283b94c8063",U,R,
     "Bin Karta and Karta Bin, without assuming either is an alias; wartime Dutch and Indonesian archival discovery",
     "No compatible Army name in the bounded scan. An Indonesian finding aid uses bin Karta within a longer distinct name; that usage does not identify the indexed person or confirm a nationality, unit, or previous job.",
     "Obtain the entire signed name and filing context; only then check appropriate official records using locally attested spelling.",()),
    (40,392,"3a441cb3-90cd-5fe7-a9da-b2806f735ae7",U,R,
     "Arnold A. Karton, Arnold Karton, and Karton with reversed name order; Army and wartime employment",
     "No compatible Army name. Search pages commonly use Karton as a word rather than a personal surname; no source reviewed ties a year, locale or work role to this filing.",
     "Confirm the original handwriting and identify a recruiting location before searching local employment sources.",()),
    (41,392,"63a16e45-c6a1-526f-970b-f0bdea7f6ddc",M,I,
     "Fred Karwacki, Frederick Karwacki and distinct similar given names; wartime letters, Army and school discovery",
     "One Army first-and-surname entry is a private lead only because the index has no initial or field. The letter collection lists a differently named Karwacki and does not tie the same-name student lead to OSS.",
     "Check the original signed given name, birth year or locality and first assignment before assigning school or employment.",("harvey",)),
)


def catalog():
    index, army, tech, codes = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=241",locator="Printed p. 241; indicated rows",
             archival_identifier="RG 226, Entry A1-224, Boxes 391–392",rights_notes="Preserve all original index fields; protected numbers are not quoted."),
        dict(army,key=P+"army",locator="Privately verified and reviewed name-only and exact-field comparisons; protected identifiers omitted"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; enlistment-record field meanings"),
        dict(codes,key=P+"codes",locator="PDF image 50 for Rhode Island code; image 171 for civilian occupation 0-72"),
    ]

    def add(tag, url, title, creator, publisher, year, locator, quality):
        docs.append(source(P+tag,url,title,creator,publisher,year,locator,quality))

    add("prov40","https://archive.org/details/polksprovidencep1940unse/page/n402/mode/1up",
        "Polk's Providence City Directory, 1940","R. L. Polk & Co.","R. L. Polk & Co.; Internet Archive","1940",
        "Printed p. 396, scan leaf 402, middle column under Karahalios; employer abbreviated in original",C)
    add("prov41","https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1941-part-144.htm",
        "Polk's Providence City Directory, 1941","R. L. Polk & Co.","R. L. Polk & Co.; directory transcription","1941",
        "Part 144, Karahalios listings; clerk but no employer recorded",C)
    add("prov42","https://ldsgenealogy.com/RI/books/Polks-Providence-Providence-County-RI-city-directory-1942-part-148.htm",
        "Polk's Providence City Directory, 1942","R. L. Polk & Co.","R. L. Polk & Co.; directory transcription","1942",
        "Part 148, Karahalios listings; clerk but no employer recorded",C)
    add("ocs","https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_8-6-2025_a.pdf#page=35",
        "Artillery Officer Candidate School class rosters, 1940s",None,"Artillery OCS History",None,
        "PDF images 34–35, class roster 30-42, dated June 25 to September 15, 1942; Spero G. Karahalios",D)
    add("ipn","https://archiwum.ipn.gov.pl/download/1/18434/1-34074.pdf","Poles in the Special Operations Executive",
        "Waldemar Grabowski","Institute of National Remembrance","2011","The footnote listing OSS personnel in Yugoslavia; Stanley T. Karaniewski",C)
    add("greekmem","https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=2",
        "Memorial to the Greek/US Operational Group","Memorial organizers","American War Memorials Overseas",None,
        "Named personnel register, Constantinos D. Karatsikis; spelling lead, not pre-OSS employment",D)
    add("greekroll","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups: personnel",
        None,"OSS Operational Groups research site",None,"Greek personnel listing, T/5 C. D. Karatsikis",D)
    add("nyng","https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-k",
        "New York National Guard personnel federalized in 1940, K","New York State Military Museum","New York State Military Museum",None,
        "Karcher entries do not document Raymond E. Karcher's prior affiliation",A)
    add("armenian","https://www.armenianchurch.org/en/biography","Biography of Karekin II",None,"Mother See of Holy Etchmiadzin",None,
        "Different modern biography; not a matching name or period",B)
    add("wilmington","https://www.loc.gov/resource/sn78002169/1940-02-24/ed-1/?sp=3",
        "The Wilmington Morning Star",None,"Library of Congress, Chronicling America","1940-02-24",
        "Image 3, edition 1; disambiguation only, unverified OCR candidate",C)
    add("karesdir","https://ldsgenealogy.com/NC/books/Millers-Greenville-NC-City-Directory-1944-1945-part-12.htm",
        "Miller's Greenville City Directory, 1944–1945","Miller's","Miller's; directory transcription","1944–1945",
        "Part 12, restaurant listing; given names and initials do not match E. H.",C)
    add("waterbury","https://www.loc.gov/resource/sn82014085/1940-05-24/ed-1/?sp=2",
        "The Waterbury Democrat",None,"Library of Congress, Chronicling America","1940-05-24",
        "Image 2, edition 1; OCR discovery pointer, scan access unresolved",C)
    add("romanian","https://upload.wikimedia.org/wikipedia/commons/3/32/Monitorul_Oficial_al_Rom%C3%A2niei._Partea_1_1942-05-16%2C_nr._112.pdf",
        "Monitorul Oficial, Part I, no. 112","Romanian government","Monitorul Oficial; digitized scan","1942-05-16",
        "Military personnel list shows name display Rudolph Karl; not identified with the OSS filer",A)
    add("manchester","https://cdn.manchesterhistory.org/News/Manchester%20Evening%20Hearld_1945-08-30.pdf",
        "Manchester Evening Herald",None,"Manchester Historical Society","1945-08-30",
        "Wartime issue with uninitialed Mary Karlson; not a pre-OSS occupation source",C)
    add("fjc","https://www.fjc.gov/sites/default/files/materials/10/educational-media-catalog-1979.pdf",
        "Educational Media Catalog 1979","Federal Judicial Center","Federal Judicial Center","1979",
        "Speaker index and 1977 presentation by Stephen W. Karr; no 1940s identity linkage",A)
    add("purdue","https://archives.lib.purdue.edu/agents/people/3952","Karrasch, Fred",None,"Purdue University Archives and Special Collections",None,
        "Degree in 1974; later education is not prior employment or a confirmed identity match",B)
    add("reno","https://renohighalum.com/wp-content/uploads/2024/06/RHS-STDNT-RSTR-I-M-06.14.24.pdf",
        "Reno High School student roster",None,"Reno High School Alumni Association",None,"Fred C. Karrasch; different middle initial",D)
    add("harvey","https://ssghs.org/tools-resources/harvey-letters/","Harvey, Illinois Letters (World War II)",None,
        "South Suburban Genealogical & Historical Society",None,"Wartime correspondence index; Edward W. and other distinct Karwacki names",B)
    return [dict(doc,access_date=DATE) for doc in docs]


def build():
    updates, attempts, claims, affiliations = [], [], [], []
    for row,box,pid,identity,status,query,note,action,refs in CASES:
        source_keys = ["index","army",*refs]
        actually_read = [tag for tag in source_keys if tag != "waterbury"]
        updates.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,manual_review_required=True,
                            research_status=status,archival_review_priority="high",next_action=f"Box {box}: {action}"))
        attempts.append(dict(key=P+f"review-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=2,started_at=DATE+"T11:19:00-05:00",completed_at=DATE+"T11:27:00-05:00",
                             query_text=f"Printed p. 241/{row}, Box {box}: {query}.",
                             query_variant_type="individual_archival_or_period_source_review",outcome="source_reviewed",
                             sources_reviewed=len(actually_read),research_notes=note+" Reviewed source keys: "+", ".join(P+s for s in actually_read)+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
        if row not in (8,12):
            continue
        text = ("An Institute of National Remembrance study lists Stanley T. Karaniewski among OSS personnel in Yugoslavia. It does not document his prior employer."
                if row==8 else "A memorial and a roster compilation identify a probable OSS service match for Constantino D. Karatsikis. No earlier employment is established.")
        claims.append(dict(key=P+f"wartime-identity-{row}",person_id=pid,claim_type="identity",claim_text=text,evidence_paraphrase=text,
                           identity_match_assessment=note,match_notes=note,temporal_assessment="Wartime OSS identity context only; not a pre-OSS employment or predecessor assignment.",
                           source_quality=C if row==8 else D,claim_confidence="medium",publication_status="publish_qualified",
                           sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 241/{row}, Box {box}"),
                                    *[dict(source_key=P+t) for t in refs]]))
    karahalios_pid = CASES[1][2]
    tag = P+"karahalios-clerk"
    time = ("The 1940 directory names the store. The 1941 and 1942 directories list clerk without naming an employer. "
            "The January 1942 Army file supplies a broad retail-manager category for a probable same-name candidate, not a specific assignment or continuation at this store. "
            "Neither the last civilian employer nor the date of his first OSS duty is established.")
    text = "A 1940 Providence directory lists Spero Karahalios as a clerk at American Super Market. The identification with the indexed Spero G. Karahalios is probable."
    affiliations.append(dict(key=tag,person_id=karahalios_pid,organization_key=P+"american-super-market",
                             organization_name_as_found="American Super Mkt",role_title="Clerk",occupation="Retail clerk",
                             relationship_type="employment",employer_name_status="named",city="Providence",state_or_region="Rhode Island",country="United States",
                             date_precision="Observed in the 1940 city directory; start and departure dates unknown",
                             pre_oss_temporal_basis="documented_prewar",identity_confidence=Q,claim_confidence="medium",
                             source_quality=C,publication_status="publish_qualified",research_notes=time))
    claims.append(dict(key=tag+"-claim",person_id=karahalios_pid,affiliation_key=tag,claim_type="other_pre_oss_affiliation",
                       claim_text=text,evidence_paraphrase=text,identity_match_assessment=SPERO,match_notes=SPERO,temporal_assessment=time,
                       source_quality=C,claim_confidence="medium",publication_status="publish_qualified",
                       sources=[dict(source_key=P+"prov40"),*[dict(source_key=P+t,support_type="context_only") for t in (
                           "prov41","prov42","ocs","army","tech","codes","index")]]))
    orgs = [dict(key=P+"american-super-market",canonical_name="American Super Market",historical_name="American Super Mkt",
                 aliases=["American Super Mkt"],organization_type="grocery retailer",sector="business_and_industry",
                 city="Providence",state_or_region="Rhode Island",country="United States",
                 normalization_notes="Expanded the contemporary directory abbreviation only. No legal name, branch or corporate successor is inferred.")]
    return dict(bundle_version=P+"v1",reviewer="Before OSS archival reviewer",sources=catalog(),organizations=orgs,
                affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


def validate_scope(db):
    remaining = db.execute("""
        SELECT r.source_row_number, CAST(r.box_number AS INTEGER), p.person_id
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=241 AND p.research_status IN ('in_progress','candidate_found')
        ORDER BY r.source_row_number
    """).fetchall()
    if remaining != [c[:3] for c in CASES]:
        raise ValueError("Page 241 source rows, boxes, identities or review queue have changed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--database",type=Path,required=True)
    args = ap.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        validate_scope(db)
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
