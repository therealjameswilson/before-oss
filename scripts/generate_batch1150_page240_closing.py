"""Individual first-review outcomes for the remaining 26 rows on printed page 240."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1150-p240-close-"
OUT = ROOT / "research/evidence-page240-closing_batch-1150_2026-11-30.json"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
U, M, Q, H = "unresolved", "ambiguous", "probable", "high_confidence"
KAPHERR = "64bc2341-fbf9-57de-9e1a-37c1b34b105d"
KA_MATCH = ("The index prints Mildred W. Kapherr. The Brattleboro Reformer obituary of Milly K. Ellis gives her earlier name Mildred Kapherr, "
            "identifies Butler University and specifically confirms wartime OSS work. Contemporaneous Butler coverage independently places that distinctive name "
            "on campus in Indianapolis. The W. is retained as indexed; the obituary's later K. does not establish an expansion of W.")

# Row, box and UUID specify original index records, not normalized-name matches.
# A possible match remains a lead, even where published documents establish
# the namesake's work beyond doubt.
CASES = (
    (2,389,"8d46a720-d6cf-548d-9725-4dff681faedd",M,I,"James J. Kamp, James Kamp, Capt. Kamp; Army, wartime lists, and employment",
     "Padded comparison gave no hit. The Army name census returns one compatible J. and two different initials, but no linked commission or employment. Later burial and reunion notices are not linked to the indexed officer.",
     "Compare his signed middle name and commission and distinguish his file from Joseph J. Kamp.",()),
    (3,389,"2f509b5b-c155-5af0-8006-1a30d0dd13de",U,R,"Joseph J. Kamp, Joe Kamp, Joseph Kamp; wartime directories, draft lists, and archive discovery",
     "The Army name census returns one different middle initial. The draft and cemetery results include other Joseph Kamps but establish neither a J. identity nor a job. Do not associate the adjacent James filing by initials.",
     "Read the original middle name and duty context before revisiting period directories.",()),
    (5,389,"12e12d30-70a2-5a60-9d36-66a28fc3b283",Q,I,"Lincoln S. Kan, Lincoln Sat Hing Kan, Kan Yuen Fook; U.S. Army, Oxford Academic, and China and Macao material",
     "Hayashi's Oxford abstract places Lincoln Kan in OSS in Macao, but does not establish earlier work or explain the identifier conflict. A single Army name-census entry agrees on the S. initial, which does not prove that it belongs to this OSS filing. Expanded and alternate names remain search leads.",
     "Compare the original intake and commission to the wartime Macao file, then retrieve Hayashi's cited primary records for civilian history.",("hayashi",)),
    (6,389,"0d1a8705-5aa1-53d7-b774-7ba6f2197d2c",Q,I,"Paul A. Kanach, Paul Kanach and P. A. Kanach; Naval Security Group, wartime occupation and newspapers",
     "The compiled Naval Security Group roster has Paul A. Kanach with an approximate year and a grade, not a dated transfer or an OSS cross-reference. The later namesake dental practice is not attributed to the wartime filer. No compatible Army name appeared.",
     "Confirm Navy identity and duty date from a muster roll or service jacket linked to Box 389, then check earlier work.",("navyroster",)),
    (9,389,"ddd66c99-8c44-57fa-99dd-89471604427b",M,I,"Gerard J. Kane, Gerard Kane and Gerald as discovery only; Army, state roster, and period press",
     "Exact-field Army comparison did not match. The Army name census has one J. and two different initials. The Vietnam memorial is for William Gerard Kane Jr. and cannot identify the WWII filer.",
     "Compare signed initials, see whether index field is military or administrative, and obtain a prior appointment or workplace.",("nyng","virtualwall")),
    (10,389,"643673c9-4ba0-5c85-8e9c-04cc34a75cf5",M,I,"John Kane, Kane John and wartime OSS and work records; compare more specific middle names without adopting them",
     "The Army name census finds 238 entries under the same first name and surname. The unnumbered OSS row supplies no middle initial, grade or occupation; a later railway magazine and similarly named archival records are not enough.",
     "Obtain two matching identifiers from the original jacket before assigning a military or civilian career.",()),
    (15,389,"c5b4475c-2d14-5d8a-ac27-cb19c1cb51e1",M,I,"Young Kang, Kang Young, Kang Yŏng-gak and Younghill Kang separately; newspapers, Pomona and Korean wartime records",
     "The University of Hawaiʻi archive establishes that Young Kang edited The Young Korea in the 1920s. The unnumbered and uninitialed OSS row does not identify the editor; other Korean and U.S. namesakes cannot be resolved by given-name order.",
     "Find the original Korean name, recruiting location and record of assignment, then compare the newspaper and college archive.",("youngkorea",)),
    (16,389,"c3ba0ad9-de42-541d-b43c-d378197a2a7b",M,I,"Henry S. Kania, Henry Kania and Harry Kania as a search spelling; Army and New York roster",
     "The padded short field gave no match; one Army name entry agrees on S. while other Henrys have absent or different initials. The New York roster's Henry has no initial in the row and does not establish the indexed commission or a prior employer.",
     "Find original officer prefix, signed middle name, and dated appointment before identifying an Army unit or workplace.",("nyng",)),
    (19,389,"1d16cda6-5663-561c-bf1b-ee8220b56d26",U,R,"William F. Kanost; William Kanost or Frank as search only; WWII and period newspaper discovery",
     "Neither exact Army comparison nor the separate name census finds a match. County records name other William and Frank Kanosts and give no corroborated OSS link or work history.",
     "Confirm spelling and identity field in the original file and then seek a local dated employment record.",()),
    (20,390,"ef0a4a05-c1f3-56fb-8b1d-3282ad888f20",Q,I,"Somchitr Kansananda, Somchit Kansananda and Somchit Kangsanon; Free Thai accounts and Allied archive discovery",
     "Reynolds's published index cross-references Somchit Kangsanon (Kansananda) to pp. 36 and 307. The accessible chapter preview does not give the relevant account. No pre-OSS role, school or payment is established, nor can a different given name be substituted from a British file.",
     "Obtain the cited book pages through a library and use their footnotes to check the original name, assignment and earlier organization.",("thai-index","thai-chapter")),
    (21,390,"2a83932e-3078-5cd9-9340-2ec4752f36f0",U,R,"Michael A. Kanser, Michael Kanser and Kansar as discovery only; official service and period employment",
     "No match from the exact Army comparison or name census. The words also AS are preserved as printed; neither the field nor searches established a branch, alternative name, locality or employer.",
     "Request the jacket and its cross-reference to interpret also AS; do not expand it from context alone.",()),
    (22,390,"2a1dfa22-0229-57cb-9a27-20b63304816f",M,I,"Walter B. Kantack; Loew's, Harvard, military rosters, Walter W. Kantack as a separate name",
     "The Film Daily Year Book places Lt. Walter B. Kantack in the Loew's list of film-industry personnel in uniform, not in the nearby Paramount list. Harvard records the same name, but the state roster has two distinct Walter B. entries, and the padded field gave no Army hit. The Loew's position cannot yet be attributed to the OSS filer.",
     "Compare the OSS jacket's signed middle name, birth year and commissioning history with the two state files and Loew's payroll or service file.",("filmdaily","harvard","harvard34","nyng","patent")),
    (26,390,"971e3720-1899-546a-a825-5d1ae71fda68",Q,I,"Viola Kapantis; Viola Kappantis and Kapantis, Viola as search forms; Peabody directories and wartime work",
     "The 1933–34 Peabody directory image transcription has an exact-name household listing, not an occupation or OSS cross-reference. The later municipal list includes another given name under Kapantis. Nothing establishes that this is the OSS person or supplies an employer.",
     "Use the original intake's signed name and recruiting locality to compare the Peabody original and wartime occupations.",("peabody",)),
    (27,390,KAPHERR,H,T,"Mildred W. Kapherr, Mildred Kapherr, Milly K. Ellis; Butler campus press, Indianapolis, American Red Cross chronology",
     KA_MATCH+" The obituary places Red Cross work after her OSS resignation; it is not assigned as earlier employment.",
     "Check the graduation program and dated OSS intake for any work after school. Verify whether her earlier family delivery help involved wages.",("butler42","butler43","ellis")),
    (28,390,"21876cd4-424e-5f69-8392-cd2e6f6b94bb",Q,I,"Frank J. Kapitan, Frank Kapitan and Kapitany as documentary variant search; wartime Army, Connecticut and occupation",
     "The obituary describes a Stamford Frank Kapitan who served in a U.S. Army combat engineer battalion. It does not give the indexed J. or connect that soldier to an OSS posting; the Army name census yields a name with no middle initial. No civilian engineering or employer is inferred.",
     "Compare the Box 390 signed middle name with dated orders and the Stamford candidate before researching earlier work.",("frank",)),
    (30,390,"83f9b366-2bae-57ae-97ee-234e63ed039f",M,I,"Baruch D. Kaplan numbered filing; Boruch and Baruch D. surname-first; wartime schools/relief and Army",
     "The optional padded field does not return an Army hit. A name-based Army entry with D. and an unnumbered adjacent OSS filing are leads, not proof of duplication. The rabbinical or school references do not corroborate the index field.",
     "Request both folder jackets and compare the signed field and middle names before assigning any school, employer or merge.",("mir",)),
    (31,390,"e42eb6d2-8842-5371-b45a-3af9a8fed252",M,I,"Baruch D. Kaplan unnumbered filing; Boruch Kaplan and variant spelling; wartime education and Army",
     "This printed line has no protected comparison field. The name census and school references cannot establish that the adjacent numbered row is the same person or that either occupied a specific post.",
     "Read the unnumbered jacket separately and compare dated appointment and signature against the numbered Box 390 file.",("mir",)),
    (32,390,"08636b53-8db1-56ba-9f43-f756d2dc6ca3",M,I,"Gilbert D. Kaplan; Gilbert Kaplan; military and 1940 directories and institutional discovery",
     "An exact-field Army comparison yielded no hit; the name census found only a different middle initial. Uninitialed references to a prewar telegram and a later prominent namesake do not show the OSS filer's employment.",
     "Find the original D. expansion and field and compare dated locality and service before choosing an employer.",()),
    (34,390,"c78cccf9-f32d-5b90-945d-c7c8502676c4",M,I,"Jacob J. Kaplan, Jacob Kaplan and Jacob J. of Boston; Archive of Abba Hillel Silver and Army",
     "No padded field hit; the Army name census yields two compatible J. entries among 25 name entries. The American Jewish Archives names an executive-committee member Jacob J. Kaplan, but gives no field or OSS linkage. The adjacent uninitialed row encounters a different Army name and stays separate.",
     "Compare both original jackets, signed middle name and locations before attributing the Boston affiliation.",("silvers",)),
    (36,390,"4277a832-e4e3-50f4-b3e5-84fcbd4eaba2",M,I,"Joseph Kaplan; 2nd Lt Kaplan; registered officer and period civilian employers",
     "Padded field comparison produced no hit; the Army name census has 42 Joseph Kaplan entries. Other ranks or similar contemporary names on cemetery or personnel lists do not identify the printed second lieutenant.",
     "Obtain the dated commission, correct identifier type and middle name before seeking a work record.",()),
    (37,390,"d2ab1543-25df-5340-8cf9-0dae3aa167c1",M,I,"Kalman Kaplan, Kálmán or Zalman as search-only variants; wartime archive, business and immigration discovery",
     "Four Army name entries and several documentary namesakes do not identify the unnumbered OSS row. The Estonian memoir refers to an earlier different military context and cannot establish the filer or a prior employer.",
     "Confirm signed name spelling, original locale, and dated intake before comparing any civil or foreign military records.",("estonia",)),
    (38,390,"210d9407-a58e-54df-b81a-0dcee1b008a7",U,R,"Maria Kaplan, Marie or Mary Kaplan and Caplan as discovery only; wartime archives and workplace",
     "No compatible exact-given Army name. The unnumbered index supplies no middle initial, rank, post or nationality. Later same-name professional listings and different given names are not assigned.",
     "Obtain the signed spelling and service or recruitment location before any variant-based employer attribution.",()),
    (39,390,"532bca04-8b98-5641-b5c9-29ed2b638fd0",M,I,"Mildred G. Kaplan and Mildred Kaplan; civil-service, period directories and local newspaper discovery",
     "One first-and-surname Army entry lacks a middle initial. A period newspaper mentions an uninitialed namesake, but cannot establish the printed G., a name change or wartime work. No link to Sol Kaplan or another neighboring entry is inferred.",
     "Verify the signed G. expansion and any documented variant, then search occupation and local institutions.",("pittsburgh",)),
    (42,390,"73742c28-d4c2-54cf-a716-4157b9095f6a",Q,I,"Karl W. Kapp, Karl William Kapp, K. William Kapp; institutional and economic biography and OSS discovery",
     "The Historical Dictionary of Switzerland establishes a distinctive economist candidate with a matching initial and named institutions, not an OSS filing cross-reference. The wartime academic chronology is not assigned to the unnumbered indexed person from name alone.",
     "Compare Box 390's full name, birth information and expertise against his institutional papers and actual OSS appointment.",("kapp",)),
    (45,391,"f73827e4-3042-56ff-a9dd-e35e94e0fe51",Q,I,"Jacques Kapralik, Jack Kapralik as search only; Variety trade pages, Hollywood studio archives and wartime records",
     "The 1937 Variety item reports Jacques Kapralik taking on title design at Twentieth Century-Fox. The Wyoming archive independently identifies the artist and confirms Fox project work. Both document the artist, not his relationship to this unnumbered OSS filing. No studio role is assigned to the filer yet.",
     "Check Box 391 against the artist's signatures, dates and career records in collection 4064. Seek a hiring/departure record before claiming the last civilian employer.",("variety","kap-archive")),
    (46,391,"13c935d7-5e50-5e10-98b3-2429f1663a9a",Q,I,"Stanley J. Kapustka, Stanley Kapustka, Stanisław as a search variant; Army, Polish archival history and wartime jobs",
     "The IPN article names Corporal Stanley Kapustka in a Polish specialist school in London in the wartime OSS context. It does not give J. or a cross-reference, and does not put him on the separate Adrian roster. The padded field had no match and the Army name census returns a different initial.",
     "Compare the signed field and service record with the London school's staffing file before treating the school as OSS work or a preceding assignment.",("ipn",)),
)


def build():
    index, army, *_ = official()
    docs = [
        dict(index, key=P+"index", stable_url=index["stable_url"].split("#")[0]+"#page=240",
             locator="Printed p. 240; indexed rows 2–46, listed individually", archival_identifier="RG 226, Entry A1-224, Boxes 389–391"),
        dict(army, key=P+"army", locator="ASNEF.FIN.DAT exact field and name-census comparisons where applicable; fields withheld"),
    ]

    def add(tag, url, title, creator, publisher, date, locator, quality, **extra):
        docs.append(dict(source(P+tag,url,title,creator,publisher,date,locator,quality), **extra))

    add("hayashi","https://doi.org/10.1093/oso/9780195338850.003.0001","Prologue: A Trojan Horse?","Brian Masaru Hayashi","Oxford University Press","2021-05-20","pp. 1–8, public abstract only; wartime Macao identity lead",C)
    add("navyroster","https://www.navycthistory.com/all_members_service_roster_i_thru_l_2.html","Naval Security Group members service roster, I–L",None,"Naval Cryptologic History community roster",None,"Paul A. Kanach; grade and year estimate, no OSS linkage","D_correlative_or_secondary")
    add("nyng","https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-k","New York National Guard federalized personnel, K","New York State Military Museum","New York Division of Military and Naval Affairs",None,"Surnames Kania, Kane and Kantack; two distinct Walter B. entries",A)
    add("virtualwall","https://test.virtualwall.org/dk/KaneWG01a.htm","1LT William Gerard Kane Jr.",None,"The Virtual Wall",None,"Vietnam-era profile; wartime identity ruled out","D_correlative_or_secondary")
    add("youngkorea","https://manoa.hawaii.edu/koreanstudies/portfolio-item/the-young-korean/","The Young Korean","Center for Korean Studies","University of Hawaiʻi at Mānoa",None,"Collection description 1921–26, editing attribution; not an OSS linkage",B)
    add("thai-index","https://assets.cambridge.org/052183/6018/index/0521836018_index.pdf","Thailand's Secret War: Index","E. Bruce Reynolds","Cambridge University Press","2005","Index: Somchit Kangsanon (Kansananda), citing pp. 36 and 307",C)
    add("thai-chapter","https://www.cambridge.org/core/books/abs/thailands-secret-war/origins-of-the-free-thai-movement/592E7AA5DDC7D08EF2C35D8B7F9DB28C","The origins of the Free Thai movement","E. Bruce Reynolds","Cambridge University Press","2005","Chapter 1 preview; full passage unavailable in the publisher view",C)
    add("filmdaily","https://manuals.plus/m/c21d8217de31aa43c007634f869d3c5612856b8ef2c045fed7722685a64da1a9.pdf","The Film Daily Year Book of Motion Pictures, 1944",None,"The Film Daily","1944","Printed p. 157, Loew's list of personnel in uniform; candidate identity not independently resolved",C)
    add("harvard","https://www.thecrimson.com/article/1936/6/18/conant-breaks-policy-by-awarding-only/","Conant Breaks Policy by Awarding Only One Degree to Business, Political Leaders",None,"The Harvard Crimson","1936-06-18","Commencement honors list, Walter B. Kantack; same-name education lead",C)
    add("harvard34","https://www.thecrimson.com/article/1934/10/27/university-grants-more-scholarships-pa-new/","University Grants More Scholarships",None,"The Harvard Crimson","1934-10-27","Scholarship list, Walter B. Kantack '36; same-name education lead",C)
    add("patent","https://patentimages.storage.googleapis.com/51/e9/67/6554cd21b1878c/US2306700.pdf","Lighting fixture, US 2,306,700","Walter W. Kantack","United States Patent Office","1942","First page inventor and assignor; different middle initial",A)
    add("peabody","https://ldsgenealogy.com/MA/books/Polk-City-Directory-Peabody-Section-Only-1933-1934-part-11.htm","Polk City Directory: Peabody Section, 1933–1934","R. L. Polk & Co.","R. L. Polk & Co.; directory transcription","1933","Part 11, grouped name section; attribution is a lead",C)
    add("butler42","https://digital.palni.edu/digital/api/collection/p15846coll11/id/7201/download","Assembly Opens Chinese Fund Request Today",None,"The Butler Collegian, Butler University digital collection","1942-04-09","Vol. LV no. 101, front page, campaign co-chairs",C)
    add("butler43","https://palni.contentdm.oclc.org/digital/api/collection/p15846coll11/id/7371/download","Prom Chairman Lists Members of Committees",None,"The Butler Collegian, Butler University digital collection","1943-02","No. 73, front page; Kapherr's student committee role, not payroll",C)
    add("ellis","https://www.legacy.com/us/obituaries/brattleboro/name/milly-ellis-obituary?id=17242969","Milly K. Ellis obituary",None,"Brattleboro Reformer; Legacy edition","2009-07","Opening biographical paragraphs: Butler, family delivery help and service sequence",C)
    add("frank","https://www.dignitymemorial.com/obituaries/stamford-ct/frank-kapitan-7067909","Frank Kapitan obituary",None,"Dignity Memorial","2016","Wartime service paragraph; no initials or OSS link",C)
    add("mir","https://meyda.education.gov.il/files/popCharedi/files/english/High-school/Point_5%21_Book_Two_Student_Book_Unit%205.pdf","Unit 5: The Story of the Mir Yeshiva",None,"Israel Ministry of Education",None,"Vaad Hatzala and Beth Yaakov references; not linked to either OSS row",B)
    add("silvers","https://collections.americanjewisharchives.org/ms/ms4787/ms4787.069.024.1567.pdf","United Jewish Appeal, United Palestine Appeal, Montor, Henry, 1939–1940","United Jewish Appeal","American Jewish Archives",None,"MS-4787, Reel 69, Box 24, Folder 1567; executive committee letterhead",A)
    add("estonia","https://muuseum.jewish.ee/stories/Kaplan%201991.pdf","Jakob Kaplan memoir","Jakob Kaplan","Estonian Jewish Museum",None,"Reference to Kalman Kaplan in an earlier Estonian military context",C)
    add("pittsburgh","https://iiif.library.cmu.edu/file/CRI_1940_096_020_09201940/CRI_1940_096_020_09201940.pdf","The Criterion, September 20, 1940",None,"The Criterion; Carnegie Mellon Libraries","1940-09-20","Uninitialed Mildred Kaplan named in community notices; no OSS link",C)
    add("kapp","https://hls-dhs-dss.ch/de/articles/029925/2013-10-28/","Karl William Kapp",None,"Historical Dictionary of Switzerland","2013-10-28","Education and economics appointments; not an OSS identity record",B)
    add("variety","https://archive.org/stream/variety128-1937-11/variety128-1937-11_djvu.txt","Inside Stuff—Pictures: Jacques Kapralik and 20th-Fox",None,"Variety; Media History Digital Library","1937-11-17","Printed p. 31, item beginning with artist's arrival from New York",C)
    add("kap-archive","https://ahcwyo.org/2014/04/25/jacques-kapralik-and-the-art-of-film-promotion/","Jacques Kapralik and the Art of Film Promotion","American Heritage Center","University of Wyoming","2014-04-25","Collection 4064; 1939 title-sequence work and other dated projects",B)
    add("ipn","https://archiwum.ipn.gov.pl/download/1/18434/1-34074.pdf","Poles in the Special Operations Executive","Waldemar Grabowski","Institute of National Remembrance","2011","Printed p. 102, London specialist school paragraph, not the adjacent Adrian list",C)

    organizations = [dict(key=P+"butler",canonical_name="Butler University",historical_name="Butler University",
                         organization_type="university",sector="academia_and_research",city="Indianapolis",
                         state_or_region="Indiana",country="United States",
                         normalization_notes="Kapherr's student and campus campaign roles do not show employment by the university.")]
    people, attempts, claims, affiliations = [], [], [], []
    for row, box, pid, identity, status, query, note, next_step, supports in CASES:
        action = f"Request or compare Box {box}. {next_step}"
        update = dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                      manual_review_required=True,archival_review_priority="high",next_action=action)
        if pid == KAPHERR:
            update["name_variants"] = ["Mildred Kapherr","Milly K. Ellis"]
        people.append(update)
        attempts.append(dict(key=P+f"review-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T10:42:00-05:00",completed_at=DATE+"T10:48:00-05:00",
                             query_text=f"Printed p. 240/{row}, Box {box}: {query}.",
                             query_variant_type="case_specific_index_army_and_period_search",outcome="source_reviewed",
                             sources_reviewed=2+len(supports),research_notes=note+" Reviewed: "+", ".join(P+t for t in ("index","army",*supports))+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    for tag, relation, role, date, precision, statement, timing, sources, confidence in (
        ("butler-study","student","French student",None,"Undergraduate period documented in 1942–43; graduation date not established",
         "Mildred Kapherr studied French at Butler University before joining OSS.",
         "The contemporary college newspaper documents her student activities, and her obituary places the degree before OSS. It does not say that Butler employed her or that she moved directly from school into OSS.",("ellis","butler42","butler43"),"high"),
        ("campaign","volunteer","Student relief campaign co-chair","1942-04-09","Contemporary report date; duration unknown",
         "In April 1942, Kapherr co-chaired a Butler campus campaign for Chinese college students.",
         "The campus paper names the co-chairs before formal OSS creation. This was a campus fundraising role, not evidence of paid work for Butler, the YMCA, or the sponsoring international fund.",("butler42","ellis"),"high"),
        ("family-delivery","unknown","Helped deliver a family food product",None,"During the Depression, as described retrospectively; dates and pay not known",
         "Her obituary reports that Kapherr helped deliver her family's salad dressing in Indianapolis during the Depression.",
         "A single retrospective account reports family assistance; it does not establish wages, a legal employer, a formal job title or dates.",("ellis",),"medium"),
    ):
        visible = "published" if confidence=="high" else "publish_qualified"
        key = P+tag
        affiliations.append(dict(key=key,person_id=KAPHERR,organization_key=P+"butler" if relation!="unknown" else None,
                                 organization_name_as_found="Butler University" if relation!="unknown" else None,
                                 role_title=role,relationship_type=relation,start_date=date,date_precision=precision,
                                 city="Indianapolis",state_or_region="Indiana",country="United States",
                                 pre_oss_temporal_basis="documented_prewar",identity_confidence=H,claim_confidence=confidence,
                                 source_quality=C,publication_status=visible,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=KAPHERR,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=KA_MATCH,match_notes=KA_MATCH,
                           temporal_assessment=timing,claim_confidence=confidence,source_quality=C,publication_status=visible,
                           sources=[dict(source_key=P+s) for s in sources]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS archival reviewer",sources=[dict(s,access_date=DATE) for s in docs],
                organizations=organizations,affiliations=affiliations,claims=claims,person_updates=people,research_attempts=attempts)


def validate_scope(db):
    remaining = db.execute("""
        SELECT r.source_row_number, CAST(r.box_number AS INTEGER), p.person_id
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE r.source_page=240 AND p.research_status='not_started'
        ORDER BY r.source_row_number
    """).fetchall()
    if remaining != [c[:3] for c in CASES]:
        raise ValueError("Page 240 source rows, boxes, person IDs or remaining queue have changed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True, help="Private post-Army checkpoint")
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro",uri=True)) as connection:
        validate_scope(connection)
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
