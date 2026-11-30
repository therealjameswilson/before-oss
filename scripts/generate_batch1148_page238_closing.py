"""Document each remaining page 238 review without promoting namesake leads."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1148-p238-close-"
OUT = ROOT / "research/evidence-page238-closing_batch-1148_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

# A negative comparison refers only to the defined Army series. Nothing in
# these outcomes means that the full protocol, identities, or careers are exhausted.
ROWS = (
    (2,385,"e095e99c-b8e0-51e2-b3de-713170afc259",I,"Frank Judkins; Judkins, Frank; Frank C. Judkins as comparison; 1940 occupations and government archives",
     "A Texas newspaper names an Eastland lawyer and the Army file has Frank C. Judkins in a 1946 record. Neither supplies a documented bridge to this uninitialed, unnumbered filing; the attorney and Army entry are not combined.",
     "Verify the signed middle name and recruiting locality; then compare the Texas lawyer and the Army lead rather than assigning either by name.",("judkins","army")),
    (3,385,"8885d559-20aa-5f52-a440-675032871479",I,"Patricia A. Judson; Patricia Judson; P. A. Judson; campus, government and wartime work discovery",
     "The February 1942 Michigan State student paper lists Patricia Judson on a campus event committee, but gives no A. expansion or wartime agency link. A committee listing does not establish either paid work or this person's enrollment.",
     "Find the signed A. expansion and wartime recruitment locality first; compare a confirmed locality with the Michigan institution's enrollment or employment records.",("judson",)),
    (4,385,"063989a3-857a-53fd-b513-a95b39e470fc",R,"Agnes K. Juerhensen; Agnes Juerhensen; Jürhensen, Juerhanssen as search variants; wartime occupation and directories",
     "The clipped print gives Juerhensen and K.; phonetic spellings returned no corroborated person with the same initial and historic institutional connection. No listed grade or number narrows the search.",
     "Request the signed K. expansion, original surname, and address-free work or recruitment locality before pursuing period directories.",()),
    (6,385,"9d8a91c5-680b-5380-a050-6c91da3cbab0",I,"Luther E. Julian; Luther Julian; Julian, Luther E.; enlistment and workplace",
     "The optional padded comparison gives no hit. The Army name-only entry (record ordinal 4586334) has a different protected field; no document relates the two. Raymond J. Julian is a separate filing.",
     "Read the type of the printed short field and compare both an appointment and the signed E. expansion before attributing an Army entry.",("army",)),
    (9,385,"cd2002a8-4e74-5ba4-a58b-9cd731c7b6ec",I,"Lina C. Juliber; Lina Juliber; Lina Cromwell as discovery-only expansion; press bylines and wartime employment",
     "The Audubon chapter archive indexes a 1967 Arizona newspaper byline, a later lead only. None of the reviewed materials ties the writer, the proposed middle-name expansion, or a wartime workplace to this OSS entry.",
     "Confirm the C. expansion and other signed surnames in the file, then check dated wartime bylines and payroll if the newspaper identity is verified.",("juliber",)),
    (10,385,"a3524e83-bfe2-5d9b-afa6-089849da4104",R,"O. K. Julin; O K Julin; O. Julin; Julin, O.; period and military discovery",
     "The printed given and middle fields are single letters O and K. Period text-search results were noisy and did not independently identify a full name, country, or employment. No expansion is adopted.",
     "Read the signed forenames and service or work context before searching records in the confirmed jurisdiction.",()),
    (11,385,"a524e88c-7b87-5556-8985-84878cf5827e",I,"Roy G. Julow; Roy George Julow; Roy G. Julow Jr. as comparison; Army and University of Missouri",
     "The Army file lists Roy G. Julow Jr. in 1942 (ordinal 809894); Missouri's publicity inventory names Roy G. Julow and Washington's faculty catalog cites a 1940 Missouri B.A. It lists Washington employment beginning in 1948. Neither the suffix nor the Army and university records are independently tied to the unnumbered OSS entry.",
     "Confirm whether Junior appears on the intake and compare military dates and the original Missouri student file. Do not use the later university job.",("army","julow-mo","julow-wa")),
    (13,385,"fdc21d73-5441-5ad0-9170-b8be6bdbc216",I,"Harry G. Jung; Harry Jung; Jung, Harry G.; RCA, Army and oversight archives",
     "Veterans Affairs publishes a same-initial Philadelphia veteran's RCA-to-Army chronology and 104th Infantry Division service. It gives no OSS linkage, and the index has no grade, locality or number to bridge the RCA employer. Other Harry Jung results describe distinct people.",
     "Check the original file for the G. expansion, recruitment location and duty history; only then corroborate any RCA work.",("jung",)),
    (14,386,"03f2286d-d133-5309-a658-9252bd3adf6a",R,"Leo J. Jungen; Leo Jungen; J. Leo Jungen for discovery; Army and institutional work",
     "No corresponding index field is available. The exact name-led Army comparison found no candidate of this first and last name with a compatible middle initial. Federal digital leads did not provide a named dated assignment.",
     "Identify the signed J. expansion and prewar address-free locality and search the relevant branch or local directory from that anchor.",("army",)),
    (16,386,"b4a09fd9-4cea-5752-8560-30d2f918474b",I,"Harold S. Junker; Harold Junker; H. S. Junker; Army, regional institutional records and 1940 occupation",
     "The 1942 Army name-only entry, ordinal 1488930, has no identifier against which to compare the OSS filing. Uninitialed local references and the biographical archive for Buford H. Junker cannot prove Harold's identity or work.",
     "Pull the signed middle name and corroborate the original service number and entry date before interpreting the candidate occupation.",("army",)),
    (17,386,"d9d3a3be-f38d-52a2-a353-a8114552b907",I,"Otto Juracek; Juráček; Civilian Conservation Corps, Santee and wartime work",
     "There was no exact Army field hit and no compatible Army name hit. A South Dakota CCC roster discovery lead points to a Santee enrollee at Este in 1939, but its underlying original roll and an overlap with the OSS file are unverified.",
     "Obtain the signed name and recruiting locality and compare the original CCC Company 789 enrollment file if Santee is supported.",("army",)),
    (19,386,"da193553-1780-543f-a602-8b99864fc29d",I,"Frank Jurgaitis; Frank V. Jurgaitis; F. Jurgaitis; operational rosters, period Lithuanian press and civilian work",
     "The private exact Army comparison found no hit. The candidate Frank V. Jurgaitis (ordinal 5922839) has a different field. A compiled OSS roster names F. Jurgaitis but gives neither a middle initial nor a pre-OSS workplace. The sources cannot be joined by the initial and surname alone.",
     "Check the original detail orders against indexed field and signed middle name before accepting the Army occupation or any OSS assignment.",("army","jurgaitis")),
    (20,386,"b121fd70-0959-5ace-9c26-5ea3f43cf990",I,"Walter A. Jurgens; Walter Jurgens; Walter Jürgens as discovery; wartime Army and civilian work",
     "No exact field hit. The name comparison yielded two Army candidates, one with A. and one with no middle, both with different fields and distinct occupations. A surname accent is not a correction.",
     "Read the initial expansion, printed field label and duty dates; corroborate a dated employment entry using the verified identity only.",("army",)),
    (21,386,"0ae910a8-ffb9-5978-b6e4-1fd52514ba82",I,"Archie J. Jurich; Archie Jurich; University of Wyoming, Rock Springs, Camp Ritchie, military and occupations",
     "Wyoming's trustees' report names Archie J. Jurich as a 1943 graduate, and his obituary describes completed coursework in 1942, Army service and a teaching job beginning in 1947. Neither links his service to this protected index field, for which the exact Army search found no hit. The teaching job is postwar in any case.",
     "Compare the signed middle name, field and military school or duty orders before linking the Wyoming education lead.",("army","jurich-uw","jurich-obit")),
    (24,424,"bc16b761-de69-5849-8ec5-57f5e355c606",R,"Robert W. Jurtz; Robert Jurtz; Jurtz, Robert W.; wartime service and occupations",
     "The name and exceptional Box 424 are preserved. The six-digit field is outside the fixed-width Army field comparison and the name-led scan produced no candidate. Alternate surname hits do not establish a spelling variant or work.",
     "Ask for Box 424 specifically. Verify the field type and signed surname before comparing a dated Navy or other service register.",("army",)),
    (25,386,"39d59f87-6b64-51df-8022-693465a56c91",I,"Cecelia C. Justice; Cecilia Justice; Cecelia Cannon Justice as comparison; wartime employers and directories",
     "Maryland's Baltimore marriage index includes Cecelia Cannon in a 1940 civil entry under Justice. It neither shows her occupation nor bridges her to the unnumbered index record; the expansion is not adopted.",
     "Verify the signed names and recruitment locality. If Baltimore is documented, check a 1940s directory or appointment, not the civil index alone.",("justice",)),
    (26,386,"ff614590-2712-51b6-a30c-0e573e67c673",R,"Salem B. Jusuf; Salem Jusuf; Salim, Yusuf and Yussof as discovery variants; wartime rosters and jobs",
     "The image reads Jusuf with B. and no grade or number. Transliteration searches did not confirm a signed identity, location or dated appointment. No nationality or spelling replacement is inferred.",
     "Read the signed original name, language or place information, and dated assignment, then rerun discovery for that documented spelling and context.",()),
    (28,387,"dac2f4da-2d08-5c87-8642-e05f7766a980",R,"Leslie W. Kaatz; Leslie Kaatz; Kaatz, Leslie W.; Army and civilian directories",
     "The exact Army check and a name-led comparison gave no match. Later legal discovery and other Kaatz entries give no verified wartime overlap; no details from later litigation are relevant to the project.",
     "Use the signed W. expansion, the actual field label and the first wartime duty record before choosing a workplace or unit.",("army",)),
    (29,387,"c8b1e1e1-f61c-51dd-93e6-bfab143e1e80",I,"George J. Kabat; George Joseph Kabat as discovery; Maryland faculty, Trinidad junior college, 1942 Army",
     "The 1947 Office of Education profile places the same-named educator on the University of Maryland faculty before joining the Army in 1942 and records prior junior-college leadership. The 1942 Army name candidate (ordinal 874618) has a different field; the optional padded check had no match and no source independently connects the educator to the OSS file.",
     "Check signed name, index-field type and date of first assignment against the educator's 1942 orders; then document Maryland and Trinidad separately if identity is confirmed.",("army","kabat")),
    (32,387,"613cb817-4d69-5b5c-bcbb-51aeee47eaff",I,"Edward F. Kaczka; Edward Kaczka; Kaczka, Edward F.; Army and period occupations",
     "The padded Army comparison returned no match; two plausible Army names include one clear F. but both fields differ from the index. The Pocono Record's namesake was born in 1929 and the notice names a later business; it is not usable as prewar evidence.",
     "Inspect the seven-digit field label and signed F. expansion. Compare with a dated service document before assigning either Army occupation.",("army","kaczka")),
    (33,387,"708ce912-7f40-5c3c-bd17-3b96f829f4ca",I,"Alexander R. Kaczmarek; Alexander Kaczmarek; Aleksander as discovery; wartime Army and employment",
     "An Army entry at ordinal 3713112 agrees in first name and initial but the OSS index gives no field to verify it. Modern professional hits do not establish what the wartime filer did.",
     "Seek the signed R. expansion and duty dates before verifying whether the Army candidate is the same person and interpreting its civilian field.",("army",)),
    (34,387,"4577de79-adea-5cb3-92f2-7966f131d484",I,"Richard J. Kaczmarek; Richard Kaczmarek; Kaczmarek, Richard J.; Army, National Guard and 1940 work",
     "Exact field check found no result. Three name leads in the Army file all have different fields, and the state military museum's 106th Field Artillery name has a different field and no middle initial. None establishes this person's employment.",
     "Compare the signed J. expansion, protected field type and transfer documentation; keep the three Army leads separate.",("army","kaczmarek")),
    (36,387,"02fc7c0b-7f35-5f7c-9b8d-b0742e52bd66",I,"Haig Kafafian; Kafafian, Haig; engineering school, 1942 Army, patents and early engineering",
     "The Army dataset has a single compatible name (ordinal 2003562), but the index contains no field to verify. A 1977 Congressional Record tribute names electrical engineering study and teaching without dates; the 1970 ERIC report is postwar. Neither links a named employer to this filing before OSS.",
     "Use original papers and the engineering school register to date education and early work; match the Army record independently before interpreting its civilian category.",("army","kafafian-gpo","kafafian-eric")),
    (38,387,"7e99fff5-b8ce-5b7c-a1e5-c7e675a7eb99",R,"Barbeth S. Kahle; Barbeth Kahle; distinct given-name search before any Barbara or Elisabeth variant; wartime work",
     "Barbeth and S. are legible; no contemporaneous source tied the distinctive given name to a workplace and the name-only Army comparison found none. A bare later name index does not establish an identity or earlier job.",
     "Check the signed given name and initial before looking for an alternate surname, civilian payroll or wartime orders.",("army",)),
    (39,387,"5d899aa6-cbf4-5a9b-91e2-78c5a06e5149",R,"Louis G. Kahle; Louis Kahle; Kahle, Louis G.; regional directories and military archives",
     "No exact match or compatible name-led Army candidate. Earlier Louis Kahle directory and historical wartime references do not connect the same middle initial, era and branch to the OSS filing.",
     "Use original duty records to establish the G. expansion, field type and locality before selecting a period directory.",("army","kahle-directory")),
    (40,387,"ade8c104-a2ea-5c46-8829-1c094c0ae503",I,"Robert L. Kahle; Robert Kahle; Robert L Kahle Army 1942; wartime civilian occupation",
     "The two exact-initial Army name entries (ordinals 2041560 and 4150300) both disagree with the index field, and the records have different jobs and dates. Neither is promoted and the neighboring Kahle rows are kept separate.",
     "Request the original L. expansion, field label and unit before checking the two leads against the personnel file.",("army",)),
    (41,387,"0283fd45-9e4c-50ba-8d35-e4e0ca6783a9",I,"Alfred Kahn; Kahn, Alfred; trade directories, Army and wartime affiliation",
     "Nine Army name leads were compatible with an uninitialed Alfred Kahn, all with different fields; the exact comparison gave no result. Famous writers, economists and the other Kahn entries are not merged or used as a source of this person's work.",
     "Obtain signed middle name, field type, locality and duty order before resolving occupational or namesake leads.",("army",)),
)


def citations():
    idx, army, *_ = official()
    return [
        dict(idx, key=P+"index", archival_identifier="RG 226, Entry A1-224, Boxes 385–387 and 424",
             locator="Printed p. 238, original names, row positions and box labels"),
        dict(army, key=P+"army", locator="Pinned 9,200,232-record Army bulk series; case checks record ordinals and comparisons only, numbers withheld"),
        source(P+"judkins","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/373d1f5b-9b8e-4699-babb-6140e972a8ef/content",
               "Contemporary Eastland newspaper issue, March 13, 1936",None,"Southwest Collection, Texas Tech University","1936-03-13","Eastland attorney Frank Judkins, identity unverified",C),
        source(P+"judson","https://archive.lib.msu.edu/DMC/state_news/1942/state_news_19420217.pdf",
               "Michigan State News, February 17, 1942",None,"Michigan State University Libraries","1942-02-17","Campus committee listing for Patricia Judson, no initial or employment",C),
        source(P+"juliber","https://static1.squarespace.com/static/5b899269aa49a146e37bca78/t/5bbc06bce79c7072268d8d03/1539049148777/Index%2C%2BVol.%2B1%2C%2BOur%2BChapter%2B%2B%271953-%2768.pdf",
               "Index to the History of the Maricopa Audubon Society, Book One","Maricopa Audubon Society","Maricopa Audubon Society",None,"p. 12, index entry for Lina Juliber's January 1967 story",B),
        source(P+"julow-mo","https://files.shsmo.org/manuscripts/columbia/C4778.pdf","University of Missouri Office of Public Information Records",
               "State Historical Society of Missouri","State Historical Society of Missouri",None,"Collection C4778, folder 52, Roy G. Julow (folder dates 1938–1941)",B),
        source(P+"julow-wa","https://www.washington.edu/students/gencat/archive/GenCat1949-50v1.pdf","University of Washington General Catalog, 1949–1950",
               "University of Washington","University of Washington","1949","Alphabetical List of the Faculty, printed p. 42; Roy George Julow, Missouri degrees and later Washington position",B),
        source(P+"jung","https://news.va.gov/wp-content/uploads/sites/3/2019/01/CGM-Program-FINAL-.pdf","Harry Jung, U.S. Army 1942–1945",
               None,"U.S. Department of Veterans Affairs",None,"Veteran profile; RCA and unit history for a same-initial candidate, no OSS bridge",B),
        source(P+"jurgaitis","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups personnel roster",
               None,"OSS Operational Groups roster project",None,"Roster lists F. Jurgaitis and military grade without a full name or civilian role","D_correlative_or_secondary"),
        source(P+"jurich-uw","https://www.uwyo.edu/trustees/_files/docs/2013-board-meeting-materials/May_2013_Report.pdf","University of Wyoming Board of Trustees’ Report, May 9–10, 2013",
               "University of Wyoming","University of Wyoming","2013-05","Named education entry for Archie J. Jurich",B),
        source(P+"jurich-obit","https://www.grandtetonfuneralhomejackson.com/obituaries/archie-jurich","Archie Jurich obituary",None,"Grand Teton Funeral Home","2018","Education and service paragraphs distinguish a 1947 teaching contract from prewar schooling","D_correlative_or_secondary"),
        source(P+"justice","https://msa.maryland.gov/megafile/msa/coagserm/cm1100/cm1134/000000/000058/pdf/msa_cm1134_000058.pdf","Baltimore City Health Department marriage index, 1940",
               "Baltimore City Health Department","Maryland State Archives","1940","Justice surname page; unrelated civil details not copied",A),
        source(P+"kabat","https://files.eric.ed.gov/fulltext/ED616487.pdf","School Life, October 1947 — George J. Kabat",
               "U.S. Office of Education","Federal Security Agency; digital copy via ERIC","1947-10","Printed p. 8, pre-Army Maryland faculty for a same-named educator; no independent file link",A),
        source(P+"kaczka","https://www.legacy.com/us/obituaries/poconorecord/name/edward-kaczka-obituary?id=27736013","Edward Kaczka obituary",
               None,"Pocono Record via Legacy","2003","Early lines give birth year and later business for a distinct lead",C),
        source(P+"kaczmarek","https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-k",
               "27th Infantry Division: military personnel federalized in 1940, Last names K","New York State Military Museum",
               "New York State Military Museum and Veterans Research Center",None,"Richard Kaczmarek, 106th Field Artillery, different protected field",A),
        source(P+"kafafian-gpo","https://www.govinfo.gov/content/pkg/GPO-CRECB-1977-pt29/pdf/GPO-CRECB-1977-pt29-1-3.pdf","Haig Kafafian—Serving the Disabled",
               "Rep. George E. Danielson","Congressional Record, Government Publishing Office","1977-11-04","Printed pp. 37416–37417; early study and teaching listed without dates",A),
        source(P+"kafafian-eric","https://files.eric.ed.gov/fulltext/ED043171.pdf","Study of Man-Machine Communications Systems, Second Report, vol. I",
               "Haig Kafafian","Cybernetics Research Institute, via ERIC","1970-02","Title and document resume; postwar only",B),
        source(P+"kahle-directory","https://libsysdigi.library.uiuc.edu/ilharvest/ESLDirectory/5287635/v01912/eaststlouiscityd-v01912pt1_opt.pdf",
               "East St. Louis City Directory, 1912",None,"University of Illinois digital collection","1912","Street directory section has Louis Kahle, no middle initial to link to OSS",C),
    ]


def build():
    docs = citations()
    keys = {s["key"] for s in docs}
    people, attempts = [], []
    for row, box, pid, status, query, note, step, refs in ROWS:
        action = f"Review Box {box}. {step}"
        consulted = [P+s for s in ("index", *refs)]
        assert set(consulted) <= keys
        people.append(dict(person_id=pid, identity_status="ambiguous" if status == I else "unresolved",
                           identity_evidence=note, research_status=status, manual_review_required=True,
                           archival_review_priority="high", next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             attempt_number=1, started_at=DATE+"T09:40:00-05:00", completed_at=DATE+"T09:49:00-05:00",
                             query_text=f"Printed p. 238/{row}, Box {box}: {query}. Index, targeted official/digital discovery and work leads.",
                             query_variant_type="case_level_archival_handoff", outcome="source_reviewed",
                             sources_reviewed=len(consulted), rejection_reasons=note,
                             research_notes=note+" Consulted: "+", ".join(consulted)+".",
                             next_action=action, research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1", reviewer="Before OSS page 238 closing reviewer",
                person_updates=people, research_attempts=attempts, sources=[dict(s, access_date=DATE) for s in docs])


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
