"""Replay all 27 remaining first dispositions for printed p. 205."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1115-p205-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page205-closing_batch-1115_2026-11-29.json"
D = "D_correlative_or_secondary"
HERMANNS = "dc93bea7-f62f-5ab4-9017-5150125cea08"
HERMSDORF = "d11ff31b-95cf-5a32-aa0c-83f3a83c6402"
HESLIP = "f9d38086-f5aa-53c6-b4aa-d579d616a5ee"
HERMANNS_ID = ("The uncommon full name appears in the OSS index and on the signed May 4, 1945 letter "
               "to Senator Saltonstall explicitly describing former OSS service. The Trust and the 1942 "
               "Harvard event notice connect the named author and lecturer.")
HERMSDORF_ID = ("The distinctive full name and middle initial match a 1947 National Archives voucher. "
                "Lucas Delattre identifies Harry Hermsdorf in the wartime OSS context. Neither source resolves "
                "the unlinked Army name hit or establishes a prior employer.")

# Page row, stable person, query names, identity disposition, name hits in the
# official Army file (none linked), individualized conclusion, sources.
REVIEWS = """2|cbf3ca6f-857c-546b-8ba6-22fdbb3f18df|James M. Herd / James Herd|ambiguous|1|The single same-name Army entry has no comparative field in this filing or independent wartime tie. No earlier occupation is attached.|-
4|10dca932-65e0-5fb1-9e74-702470ccd09e|Joseph P. Hereford / Joseph Hereford|unresolved|0|No short-field or name agreement appears in the Army file. The Texas A&M news item identifies Leslie R. Hereford Jr.; his service and later job do not belong to Joseph.|tamu
5|0f6843ba-7de3-5885-b20a-e418282ba8b2|Mina L. Hergenhan / Mina Hergenhan|unresolved|0|Exact and uninitialed wartime workplace and federal searches did not tie Mina to an earlier job. A wartime gazette lists a Hergenhan with a different given name.|nz
7|af31d765-83f7-528d-8b95-486b90a0e4a4|Martin J. Hering / Martin Hering / Martin J. Herring|ambiguous|1|One Army name and initial entry is not tied to the shorter printed field. Herring variants and civilian occupation searches did not corroborate that identification.|-
8|d10c3253-2ed2-559d-a104-af79a3955f4f|H. J. Herlick / H J Herlick / H. J. Herlik|unresolved|0|The Stratford directory has the reverse initials J. H., not authority to swap the printed initials. No wartime identity tie was established.|stratford
9|81efda84-0bc1-5857-b280-bb8b6e3d9a2a|Leroy T. Herlihy / Leroy Thomas Herlihy|unresolved|0|Neither the protected field nor the full name and initial yields an Army match. Newspaper snippets combining different names do not establish an occupation. No expansion of T is accepted.|-
10|03eeb466-cdc4-5102-a320-575acffae8b9|Charles L. Herman Jr. / Charles L. Herman|ambiguous|4|Four Army entries share name, initial and suffix, but the index has no comparative field or corroborated assignment. No earlier occupation is attributed to this specific person.|-
15|dc93bea7-f62f-5ab4-9017-5150125cea08|William Hermanns / Wilhelm Hermanns|high_confidence|0|A signed 1945 letter independently confirms his OSS service. The earlier New York workplace is reported, while radio work and the Harvard talk are not proved to be payroll jobs. The inventor Wilhelm is not linked.|saltonstall ndl trust school crimson papers book front patent
16|d11ff31b-95cf-5a32-aa0c-83f3a83c6402|Harry K. Hermsdorf / Harry Hermsdorf|high_confidence|1|A government voucher and archival biography corroborate the rare name in wartime or immediately postwar context, not the earlier employer. The Army namesake has no protected-field bridge.|voucher delattre
18|d234f5cd-ad2b-507b-a60f-a8c66052761e|Bernard M. Herrel / Bernard Herrel / Bernard M. Herrell|unresolved|0|A Bernard Herrell obituary describes Army service but lacks the indexed middle initial and OSS linkage. The extra L is not an accepted variant.|bernard
21|eeb48430-7c16-5cb8-86f4-122c558234fd|Kenneth W. Herrick / Kenneth Herrick|ambiguous|2|Two Army entries with the same name and initial do not match the protected identifier in the index. They cannot establish one person's earlier occupation.|-
23|6ec962e9-84a5-58f5-aa4d-2bc3ec3a51a5|Gertrude Herrmann / Gertrude Hermann|unresolved|0|A Connecticut newspaper names Gertrude Hermann with one final N but gives no OSS link. No prior job or supported alternate spelling was established.|manchester
24|e3261f6d-b6b0-5c9e-8235-ea1a67826bd2|Henry R. Herrmann / Henry R. Hermann|ambiguous|1|An Army name match has no comparative field. Postwar directory mentions with a different middle initial do not establish his earlier work.|-
25|333f20c1-ec5a-5581-969c-0516ce13b336|Nicole J. Herrmann / Nicole Herrmann / Nicole Hermann|unresolved|0|French archival and wartime name searches did not confirm identity. The historical dictionary author is a later and differently filed author without a wartime tie to the index.|ccomptes
27|fb0f132f-35a9-51ee-9c69-e792b7dd6fcf|George E. Herron / George Herron|ambiguous|3|Three Army entries share the name and initial; the index supplies no protected comparative field. A directory name hit does not identify one of them or an employer.|-
29|8edf4224-4d43-5148-8642-0cdbcda3b61d|Stephanie Hers / Stéphanie Hers / S. Hers|unresolved|0|French and Belgian searches and English-language wartime records did not link the printed identity. An official interview uses Hers as a pronoun, not as a surname.|countryman
30|b2ba9c3b-0dd3-5276-922e-05109eefc9a0|Arthur B. Hershey / Arthur Hershey / Arthur B. Hersey|unresolved|0|The Pennsylvania memorial is a name match without an independent OSS or occupational connection. Similar Hersey names do not match the indexed particulars.|arthur
33|22ccaa81-cddf-57cc-b548-5184f47ac794|Helmut R. Hertel / Helmut Hertel|ambiguous|0|A German labor-history finding aid gives Helmut Hertel as a pseudonym of Franz Bögler, but no source links that alias to the printed middle initial or OSS filing.|boegler
34|9838792a-2c53-5752-8e2e-d23605bb5ed7|Leo Hertel / Leo Härtel|ambiguous|1|An Army exact-name entry has no comparative field. A study of a Cistercian historian is a separate unlinked biography, not evidence about the indexed person's occupation.|leo
35|bac0c736-e5ca-5cf8-a2f4-efa0787208d6|David L. Hertz / David Hertz / David L. Herz|unresolved|0|Exact and variant workplace searches did not tie the index identity to a dated job. No later name or adjacent filing is treated as corroboration.|-
36|877c0957-8ace-5cd0-944c-38ddef9a0fd1|Karl H. Hertz / Karl Hertz / Carl H. Hertz|ambiguous|1|One Army name and initial match has no protected comparison field or independent positive tie. No spelling variant, military branch, or job is assigned.|-
38|68ef4b40-7f85-5981-9370-abdef9ff0b32|Anna Herz / Anna Hertz|unresolved|0|A Krefeld biographical entry describes a same-name individual but no source links her to this filing. No workplace or alternate identity is established.|krefeld
40|decc3de1-0883-53fb-ad76-831d3a45f405|Marianne Herz / Marianne Hertz|unresolved|0|A name lead uses Hertz and a separately documented chronology. No independent evidence ties the two spellings together for this person or establishes her earlier job.|stein
41|17337ff5-11db-5519-a1d8-1cdcb84939e9|Detlef J. Herzberg / Detlef Herzberg|unresolved|0|Wartime archival search results do not combine the distinctive given name, surname and printed initial with an earlier job. No nationality is inferred.|-
42|671a9a71-6855-59a8-a8fb-95497527cbb5|Hildegard S. Herzberg / Hildegard Herzberg|unresolved|0|A later German newspaper entry uses the uninitialed birth surname in a different context. It does not establish the same wartime person, a name change or a job.|ost
43|67ce66c1-39f6-51db-8e84-ab0bd8a08f77|Stephen Herzeg / Stephen Herczeg / István Herzeg|unresolved|0|The variant Herczeg yields other name leads but no linked wartime identity. Do not transfer Béla Herczeg's adjacent profile's evidence.|-
46|f9d38086-f5aa-53c6-b4aa-d579d616a5ee|Robert L. Heslip / R. L. Heslip / Robert L. Heslop|ambiguous|1|The index prints Lt Col and British A. The U.S. Army name hit is unlinked, and the Gazette promotion identifies E. T. Heslop, not Robert L. Neither identifies a preceding British assignment.|gazette"""


def sources():
    index, army, *_ = official()
    result = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 329–331",
             locator="Printed p. 205, names, grades and notation; protected fields omitted"),
        dict(army, key=P+"army", access_date=DATE, locator="ASNEF.FIN.DAT; 9,200,232 records, p. 205 name and abbreviated-field diagnostic"),
    ]
    # Key, full supporting item URL, title, repository, date, locator, quality.
    rows = (
        ("tamu", "https://newspaper.library.tamu.edu/lccn/sn84009780/1949-03-07/ed-1/seq-2.pdf", "The Battalion, March 7, 1949", "Texas A&M University Libraries", "1949-03-07", "Image 2, Baker–Hereford", C),
        ("nz", "https://library.victoria.ac.nz/databases/nzgazettearchive/pubs/gazettes/1942/1942%20ISSUE%20086.pdf", "New Zealand Gazette, Issue 86", "Victoria University of Wellington Library", "1942-09-15", "Military area listing; differently named Hergenhan", A),
        ("stratford", "https://www.perthcounty.ca/en/living-here/resources/files/Archives/Vernon-Directories/1919.pdf", "Vernon's Stratford directory, 1919", "Stratford–Perth Archives", "1919", "Street directory, reverse initials J H", C),
        ("saltonstall", "https://upload.wikimedia.org/wikipedia/commons/2/29/NDL12879852_383.6_Prisoners_of_War%2C_German.pdf", "William Hermanns to Senator Leverett Saltonstall, May 4, 1945", "SWNCC files; National Diet Library scan", "1945-05-04", "383.6, box 92, NDL PID 12879852; signed letter identifying former OSS position", A),
        ("ndl", "https://ndlsearch.ndl.go.jp/en/rnavi/occupation/SWD_1", "SWNCC and SANACC Decimal Subject Files, 1944–1949", "National Diet Library", None, "Series guide, 383.6 German Prisoners of War, 1945–46", A),
        ("trust", "https://williamhermanns.com/Doc/William%20Hermanns%20biography%202010.pdf", "Biographical Notes on William Hermanns (1895–1990)", "William Hermanns Trust", None, "First page; early broadcasting, New York, Harvard and OSS", D),
        ("school", "https://www.nyise.org/apps/pages/index.jsp?uREC_ID=391560&type=d&pREC_ID=926567", "Historical Documents", "New York Institute for Special Education Archive and Museum", None, "Dated materials using the period institute name; not proof of appointment", B),
        ("crimson", "https://www.thecrimson.com/article/1942/7/20/noted-guests-will-address-forum-today/", "Noted Guests Will Address Forum Today", "The Harvard Crimson", "1942-07-20", "Conference schedule names Hermanns and organizers", C),
        ("papers", "https://www.sjsu.edu/jwss/resources.php", "Jewish Studies Research Resources", "San José State University", None, "William Hermanns papers entry", B),
        ("book", "https://williamhermanns.com/Einstein_and_the_Poet.html", "Einstein and the Poet: In Search of the Cosmic Man", "Branden Press; book description via the Trust", "1983", "Book description, early German radio work and wartime recollections", C),
        ("front", "https://tile.loc.gov/storage-services/master/gdc/gdcebookspublic/20/20/71/89/21/2020718921/2020718921.pdf", "Protest and Mutiny Confront Mass Slaughter: World War I", "Digital copy via Library of Congress", "2016", "Western Front and endnote 40, citing Hermanns's memoir p. 61", C),
        ("patent", "https://www.govinfo.gov/content/pkg/FR-1943-07-13/pdf/FR-1943-07-13.pdf", "Federal Register, July 13, 1943", "Government Printing Office", "1943-07-13", "Printed p. 9581; Wilhelm Hermanns patent notice", A),
        ("voucher", "https://www.archives.gov/files/research/jfk/releases/104-10165-10139.pdf", "Travel and expense vouchers", "National Archives JFK Assassination Records Collection", None, "104-10165-10139; Hermsdorf voucher referring to February 12, 1947 foreign-duty data sheet", A),
        ("delattre", "https://erenow.org/ww/spy-heart-third-reich-extraordinary-story-fritz-kolbe/12.php", "A Spy at the Heart of the Third Reich", "English book text mirrored by Erenow", None, "Chapter 12, Harry Hermsdorf liaison reference", C),
        ("bernard", "https://www.legacy.com/us/obituaries/fredericknewspost/name/bernard-herrell-obituary?id=19812627", "Bernard Herrell obituary", "The Frederick News-Post; Legacy", "2014", "Military-service paragraph, unlinked namesake", C),
        ("manchester", "https://cdn.manchesterhistory.org/News/Manchester%20Evening%20Hearld_1945-09-15.pdf", "Manchester Evening Herald, September 15, 1945", "Manchester Historical Society", "1945-09-15", "Notice for Gertrude Hermann (single terminal N)", C),
        ("ccomptes", "https://www.ccomptes.fr/sites/default/files/2017-06/20110620-conference-NHermann-Mascard-dictionnaire-personnel-Cour-des-comptes-Napoleon.pdf", "Présentation du dictionnaire du personnel de la Cour des comptes nommé par Napoléon", "Cour des comptes", "2011-06-20", "Author line, Nicole Herrmann-Mascard", A),
        ("countryman", "https://tile.loc.gov/storage-services/service/mss/mfdip/2011/2011cou01/2011cou01.pdf", "Interview with John R. Countryman", "Library of Congress", "2011", "Stephanie passage, Hers is a pronoun", A),
        ("arthur", "https://www.pa-roots.com/2014/02/27/silver-springs-cemetery-surnames-a-k-west-hempfield-township-lancaster-county/", "Silver Springs Cemetery transcription, A–K", "PA-Roots", None, "Arthur B. Hershey, unlinked name only", D),
        ("boegler", "https://api.pageplace.de/preview/DT0400.9783111510002_A19964415/preview-9783111510002_A19964415.pdf", "Inventar zu den Nachlässen der deutschen Arbeiterbewegung", "De Gruyter published inventory preview", None, "p. 71, Franz Bögler entry lists alias Helmut Hertel", B),
        ("leo", "https://bazhum.muzhp.pl/media/texts/nadwarcianski-rocznik-historyczno-archiwalny/2007-numer-14/nadwarcianski_rocznik_historyczno_archiwalny-r2007-t-n14-s329-331.pdf", "Odsłonięcie grobu Leo Hertela (1864–1944)", "Nadwarciański Rocznik Historyczno-Archiwalny; BazHum", "2007", "pp. 329–331, church historian lacking OSS linkage", C),
        ("krefeld", "https://gisdata.krzn.de/files/stolpersteine/krefeld/6.pdf", "Coppel, Alfred-Antonie; related Anna Herz entry", "Krefeld historical memorial documentation", None, "Unlinked same-name profile", B),
        ("stein", "https://karmelocd.de/download.html?f=edith-stein-jahrbuecher%2FJahrbuch_2017.pdf", "Edith Stein Jahrbuch 2017, Marianne Hertz entry", "Carmelite edition", "2017", "Biographical entry, different printed surname", C),
        ("ost", "https://archiv.preussische-allgemeine.de/1979/1979_08_04_31.pdf", "Das Ostpreußenblatt, August 4, 1979", "Preußische Allgemeine Zeitung archive", "1979-08-04", "An uninitialed Hildegard Herzberg, not a career record", C),
        ("gazette", "https://www.thegazette.co.uk/London/issue/36018/supplement/2209/data.pdf", "Supplement to the London Gazette, May 18, 1943", "The London Gazette", "1943-05-18", "Printed p. 2209, Lt-Col promotion for E. T. Heslop", A),
    )
    authors = {"saltonstall": "William Hermanns", "trust": "William Hermanns Trust", "book": "William Hermanns",
               "delattre": "Lucas Delattre", "ccomptes": "Nicole Herrmann-Mascard", "gazette": "War Office"}
    return result + [dict(source(P+k, url, title, authors.get(k), publisher, day, loc, quality), access_date=DATE)
                     for k, url, title, publisher, day, loc, quality in rows]


def build():
    orgs = [
        dict(key=P+"ny-blind", canonical_name="New York Institute for the Education of the Blind",
             historical_name="The New York Institute for the Education of the Blind", organization_type="specialized school",
             sector="academia_and_research", city="New York", state_or_region="New York", country="United States",
             normalization_notes="The institute archive attests the period name. The employment claim preserves and qualifies the Trust's wording."),
        dict(key=P+"harvard", organization_id="45ddf347-21c6-59f5-a8ae-517418adf941", canonical_name="Harvard University",
             historical_name="Harvard University", organization_type="university", sector="academia_and_research",
             city="Cambridge", state_or_region="Massachusetts", country="United States"),
        dict(key=P+"imperial-german", canonical_name="Imperial German Army", historical_name="Deutsches Heer",
             organization_type="military branch", sector="military", country="Germany",
             normalization_notes="First World War-era army, distinct from the later Wehrmacht. No specific unit is inferred."),
    ]
    people, attempts, claims, affs = [], [], [], []

    def ref(k, loc=None, kind="context_only"):
        return dict(source_key=P+k, locator_override=loc, support_type=kind)

    def box(row):
        return 329 if row < 8 else 330 if row < 42 else 331

    def index_ref(row):
        return ref("index", f"Printed p. 205/{row}, Box {box(row)}")

    def claim(k, pid, kind, statement, note, identity, timing, refs, q, confidence, pub, aff=None):
        claims.append(dict(key=P+k, person_id=pid, affiliation_key=aff, claim_type=kind, claim_text=statement,
                           evidence_paraphrase=note, identity_match_assessment=identity, temporal_assessment=timing,
                           source_quality=q, claim_confidence=confidence, publication_status=pub,
                           match_notes=identity, sources=refs))

    for line in REVIEWS.splitlines():
        row, pid, name, identity, matches, note, raw_keys = line.split("|")
        row, matches = int(row), int(matches)
        keys = [] if raw_keys == "-" else raw_keys.split()
        status = "needs_identity_review" if identity == "ambiguous" else "requires_archival_review"
        if pid == HERMANNS:
            status = "documented_prewar_employer_found"
        elif pid == HERMSDORF:
            status = "needs_temporal_review"
        action = f"Examine Box {box(row)} for the employment application and earliest OSS assignment."
        action += {
            8: " Confirm full given names rather than transposing the initials.",
            15: " Compare the William Hermanns papers at San José State with the New York institute's personnel records.",
            16: " Look for dated prior Army or civilian appointments, not later travel vouchers.",
            29: " Confirm the original spelling before additional Allied searches.",
            33: " Require direct alias linkage before adopting the German biography.",
            46: " Consult British officer lists with the original jacket; do not substitute the U.S. Army name hit.",
        }.get(row, "")
        people.append(dict(person_id=pid, identity_status=identity,
                           identity_evidence={HERMANNS: HERMANNS_ID, HERMSDORF: HERMSDORF_ID}.get(pid, note),
                           research_status=status, manual_review_required=True,
                           archival_review_priority="medium" if pid == HERMANNS else "high", next_action=action))
        rejected = matches + int(row in {4, 5, 8, 15, 18, 23, 25, 29, 30, 33, 34, 38, 40, 42, 46})
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 205/{row}: "{name}"; CIA/NARA and LoC discovery, historical occupation and Army identity comparison.',
                             query_variant_type="page205_closing_targeted_sources", attempt_number=1,
                             started_at=DATE+"T20:37:00-05:00", completed_at=DATE+"T20:43:00-05:00",
                             outcome="source_reviewed", sources_reviewed=2+len(keys), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note,
                             next_action=action, research_agent_version=VERSION))

    claim("hermsdorf-identity", HERMSDORF, "identity",
          "A National Archives voucher and historical study help identify Harry K. Hermsdorf. His prior employer is not established.",
          HERMSDORF_ID, HERMSDORF_ID, "The voucher concerns 1947, after OSS; no earlier employment interval follows.",
          [index_ref(16), ref("voucher", kind="supports"), ref("delattre"), ref("army")], A, "high", "publish_qualified")
    claim("heslip-identity", HESLIP, "identity", "A U.S. Army name hit has not been linked to the Lt Col filing marked British A.",
          "The London Gazette notice identifies E. T. Heslop, not Robert L. Heslip.",
          "The British A note and rank stay as printed; the U.S. Army hit lacks an independent link.",
          "The Gazette entry is for a different name and does not document an earlier assignment here.",
          [index_ref(46), ref("army"), ref("gazette", kind="contradicts")], A, "medium", "publish_qualified")

    def role(k, org, as_found, title, rel, day, basis, statement, note, q, conf, pub, refs, **extra):
        key = P+k
        affs.append(dict(key=key, person_id=HERMANNS, organization_key=P+org if org else None, organization_name_as_found=as_found,
                         relationship_type=rel, employer_name_status="named" if rel == "employment" else None,
                         role_title=title, start_date=day, pre_oss_temporal_basis=basis, identity_confidence="high_confidence",
                         source_quality=q, claim_confidence=conf, publication_status=pub, research_notes=note, **extra))
        claim(k+"-claim", HERMANNS, "other_pre_oss_affiliation", statement, note, HERMANNS_ID, note,
              [index_ref(15), ref("saltonstall"), *refs], q, conf, pub, key)

    role("ny-blind-work", "ny-blind", "New York Institute for the Blind", "Work reported; position not stated", "employment",
         None, "documented_prewar", "A Trust biography reports earlier work at a New York institute for blind students.",
         "The Trust places the work after Hermanns's 1937 arrival and before his OSS service. The role and dates are not independently confirmed. The institution's archive verifies its period name, not the appointment.",
         D, "medium", "publish_qualified", [ref("trust", kind="supports"), ref("school")],
         date_precision="Reported sequence only; no appointment date", city="New York", state_or_region="New York", country="United States")
    role("harvard-forum", "harvard", "Harvard Summer School", "Scheduled forum speaker", "professional_affiliation",
         "1942-07-20", "temporal_relation_uncertain", "The Harvard Crimson listed Hermanns as a scheduled speaker at a July 1942 forum.",
         "The event was jointly sponsored. The Trust reports an invitation to lecture and research but does not give a verified start date. His own letter dates his departure from OSS, not his entry. No Harvard staff or payroll appointment is established.",
         C, "high", "publish_qualified", [ref("crimson", kind="supports"), ref("trust")],
         end_date="1942-07-20", date_precision="Contemporary announcement of one event; not an interval of employment",
         city="Cambridge", state_or_region="Massachusetts", country="United States")
    role("broadcast", None, "Berlin Radio", "Educational playwright for radio", "professional_affiliation",
         None, "documented_prewar", "Biographical sources describe Hermanns writing educational plays for Berlin Radio before leaving Germany.",
         "The Trust biography reports his radio writing and a 1930 broadcast. The book description also describes his radio work. Neither supplies a payroll relationship, exact station entity or dates of employment.",
         C, "medium", "publish_qualified", [ref("trust", kind="supports"), ref("book", kind="supports")],
         date_precision="Interwar period; no exact appointment dates", city="Berlin", country="Germany")
    role("first-world-war", "imperial-german", "German service on the Western Front", "Soldier on the Western Front", "military_assignment",
         "1916", "documented_prewar", "Hermanns served in the German Army on the Western Front in the First World War.",
         "Hermanns's published recollections of his German military service are described by the 2016 editors, who identify and cite his 1972 memoir. The Western Front observation is much earlier than OSS and does not identify a specific unit.",
         C, "high", "published", [ref("front", kind="supports"), ref("book", kind="supports"), ref("trust")],
         date_precision="1916 Verdun episode, not the start or end of service")

    return dict(bundle_version=VERSION, reviewer="Before OSS page 205 closing reviewer", sources=sources(),
                organizations=orgs, affiliations=affs, claims=claims, person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
