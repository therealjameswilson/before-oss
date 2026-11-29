"""Rebuild the 40 remaining first reviews on printed OSS index page 188."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1091_page181_opening import DATE, MATCH
from scripts.generate_batch1097_page187_opening import C

P = "b1098-p188-close-"
REVIEWER = "Before OSS page 188 closing reviewer"
OUTPUT = ROOT / "research/evidence-page188-closing_batch-1098_2026-11-29.json"
DECISIONS = ROOT / "research/army_and_name_review_decisions_2026-11-29_batch1098_closing.csv"
RITCHIE = "36683cd0-4281-50e9-8073-68c03d1ed5cd"
HAIG = "69c4189e-d1a6-56aa-b43f-72a3557b6a44"
HALES = "8a9938e3-9df4-56b1-88c8-76d9f6566681"
RITCHIE_MATCH = ("The two distinctive indexed name elements appear in reverse given/family order. Dartmouth’s wartime directory and photograph "
                 "identify Haiden Ritchie of the class of 1944 in the Army and Egypt. Dartmouth’s later notice and the San Francisco obituary independently identify his OSS service and college.")
HAIG_MATCH = ("The indexed name matches the oral-history profile, which explicitly records OSS service and the George Chamichian birth name. "
               "WICC’s booklet identifies the same name, reserve grade and distinctive British military background before wartime OSS duty. No service-number match is asserted.")
HALES_MATCH = ("The Army entry independently agrees on Delbert R. Hales, the nonshared protected field and January 1942 entry date. "
                "His BYU archive explicitly links the same name and month to his wartime OSS service; the diary and church register identify the earlier missionary.")
HAINES_MATCH = ("The nonshared protected field and Edward W agree, and the remaining letters of H INES preserve the indexed surname order. "
                "The missing character is not independently verified; the Army observation is qualified, and no alternate spelling or employer is assigned.")
HAINAULT_LEAD = ("The French files identify Émile Louis Hainaut, while the index gives Émile Hainault and no initial or comparison field. "
                  "A role in the French Resistance and a near-name match do not independently connect the two filings.")
HALFMAN_LEAD = ("The prewar athlete and the Air Force officer share the distinctive Rollie Halfman name, and Marquette and the Senate give the same middle name. "
                 "The later register does not reproduce the indexed protected value as an exact same-line match, and the records consulted do not supply an independent OSS linkage.")

ARMY = (
    (12, "cb08bd90-0c66-5506-bfa3-9818a0dfbbb4", "Edward W. Haines", 304, "6ef65305-2f66-5307-9a02-24b418fce65d", "1944-03-28",
     "022", 171, "lawyer or judge", HAINES_MATCH, "The old legal bibliography and other similarly named lawyers do not supply a matched employer."),
    (24, HALES, "Delbert R. Hales", 305, "3b0305bb-ce3f-56ed-8d49-def97fbb8597", "1942-01-22",
     "002", 170, "actor", HALES_MATCH, "This is a broad Army code, not a documented acting engagement, theater, studio or production. Later medicine is not earlier civilian work."),
    (36, "3968d693-7ffc-5a20-a4ba-70e4d3645508", "Donald J. Hall", 305, "c266af64-d94f-59ea-805e-f5671cf03825", "1942-04-21",
     "101", 171, "bookkeeper or cashier, except bank cashier", MATCH, "The coded group does not establish a shop or a bank. Other Donald Hall filings are not merged."),
    (43, "6606a1ff-36e6-5a41-8904-5fc407e7919d", "Glenn F. Hall", 305, "f888d0a2-f544-5058-8c3b-23755cee692f", "1943-05-04",
     "170", 171, "sales clerk", MATCH, "The 1953 directory hit does not establish the earlier clerk’s employer. The Glen Cuthbert and Glenn F. filings remain separate."),
    (44, "30084765-7b8b-51f3-b28d-ff7d26d2b6a4", "Harold J. Hall", 305, "d6a1b128-081d-52ae-9ea0-c79cfca82c7c", "1942-05-11",
     "530", 174, "plumbing, gas fitting, or steam fitting", MATCH, "The code does not specify a business, particular specialty, or wage relationship."),
    (46, "41d25f5a-734f-58cd-aa90-2248547207b4", "Henry C. Hall", 305, "3d5e9c59-b16b-5f11-b079-b0be50fe9d36", "1942-05-01",
     "316", 172, "general farm hand", MATCH, "The category names no farm, owner or crop. Uninitialed Henry Hall candidates are not sufficient to identify a workplace."),
)

UNRESOLVED = """1|21656a2f-a573-57da-a922-c9ba324d7352|Clarence E. Hahn|304|identity|Clarence E. and Clarence Hahn, WWI/II rosters, earlier work and period newspapers|A VA record with this name is a First World War marker only; the records did not tie it to the distinct OSS filing or a dated job.
2|405ffaae-2322-59de-ad81-a593473ba1bc|Gerard J. Hahn|304|archive|Gerard J., Gerard Hahn and Gerard/Hahn military and earlier-work terms|No source tied the J initial and private grade to a date-bounded civilian role. The neighboring Hahn names are distinct.
3|92f72dd2-8284-5b73-bbef-4a7ba0de5c1c|John Hahn|304|identity|John Hahn, Major Hahn, wartime listings and dated occupation or employer|The uninitialed major is not safely identified by a common-name directory or a later officer. No documented earlier employer assigned.
7|d59f5aaa-d7b9-5741-ab03-e9850b2a43a0|Charles F. Haight|304|identity|Charles F. Haight and Charles Haight, period newspapers and WWII records|A Michigan period public-office lead and a Los Angeles indexing lead were not independently tied to the OSS filing. Do not adopt either locality or role.
9|69e5bc14-8040-5574-b0c4-7dfcecd2444f|Harry W. Haile|304|identity|Harry W. and Harry Haile/Hale, lieutenant, WWII service and prewar occupation|Partial or differently initialed veterans do not provide a verified identity bridge. Neither surname change nor job is assumed.
11|e1dd33e1-3c42-543c-bd98-c5cb150f4733|Émile Hainault|304|identity|Emile and Émile, Hainault and Hainaut; SHD, French resistance archives and civilian employment|The known Émile Louis Hainaut’s named occupation and resistance service stay private leads; the surname, middle name and OSS connection remain unverified for the indexed person.
13|0b2e65e5-44ac-5006-82b1-e3048bb7ff69|Robert L. Haines|304|identity|Robert L., Robert Haines and Robert Hines, wartime rolls and civilian directories|There is no corroborated match among different initials, service branches and homonyms. Do not reuse Edward W. Haines’s comparator.
14|811a40c3-a98a-5f72-a6ec-6eb0512d934f|Hazel E. Haining|304|identity|Hazel E. and Hazel Haining, WWII federal work and period accounting records|Wyoming trustee minutes and Nebraska permit registers name a later accountant. They do not bridge the wartime filing or establish a pre-OSS firm.
15|ede7fced-2fbd-533a-a13f-4ac26710cad1|Susie J. Hains|304|archive|Susie J., Susie Hains and Hains/Haines surname variants; wartime rosters and earlier work|A different middle name in an unsourced family tree is not a match. No evidence of an earlier employer.
16|069e7122-fbd1-543a-a42c-f0d0ac25b657|John R. Haire Jr.|304|identity|John R. Haire with and without Jr., WWII rosters and earlier employment|The suffix and R initial are material. Similar Haire/Haier listings do not establish two corroborators or any particular employer.
17|35a2fb08-2814-5bdd-9b64-02e5e62a8a75|Raymond L. Hairston|304|identity|Raymond L., Raymond Louis, Raymond Hairston with first lieutenant, period military and employment|A genealogy discovery and a cemetery transcription with the L initial did not link a wartime lieutenant or a dated job to this filing.
19|85f65e8c-5868-537b-91d6-a1679590c384|Edward S. Halbert|305|archive|Edward S. Halbert, Edward Halbert and captain, WWII records and civilian employers|Halbert entries with different initials do not establish a branch, civilian role or military unit. Another military Halbert is not a substitute.
22|e3d9b0b8-1f8e-5508-9206-202f366e3250|Harry M. Hale|305|identity|Harry M. and H. M. Hale, British Army major, Gazette and period occupation|The printed British A note guides the search but is not proof of a specific regiment. American veteran or different-middle-name results remain separate.
23|a7716f8b-9329-5694-96a2-29f5862d2891|William H. Hale|305|identity|William H. Hale, William Harlan and William Hale, wartime agencies and journalism|Other wartime publishers and public-diplomacy employees with similar names cannot be tied to the H-initial filing; no newspaper or agency adopted.
25|7b9e4e1c-7e30-56cb-98df-06cf55bf181e|James C. Hales|305|identity|James C., J. C. Hales and Hale/Hales, captain, British Army, Gazette and earlier work|Other officers and US namesakes do not corroborate the British A notation. Do not infer a specific service pathway or civilian employer.
26|d403c9c0-b937-50f3-bc46-1694ac081d41|William B. Hales|305|identity|William B., W. B. Hales and William Hales, WWII records and period work|The unqualified namesake listings do not independently match the middle initial and a verified biography. The other Hales rows are separate.
27|ee6c8555-21cd-5eff-916a-0d93da5c31ad|Marie K. Haley|305|archive|Marie K., Marie Haley and Haley/Hayley spelling checks, wartime staff and 1940 census discovery|An externally indexed same-name census hit supplies neither verified OSS identity nor a dated workplace. Preserve the K initial and filing.
28|9e44d562-3c97-5595-8cda-57c8f6010102|Robert J. Haley|305|identity|Robert J., R. J. Haley and Robert Haley, OSS and WWII records, earlier work|Common military names with differing branches or initials do not supply two independent matching details. No employer assigned.
29|8d85cede-d897-542a-a3fa-1bf31cc8146c|Teresa A. Haley|305|archive|Teresa A., Teresa/Theresa and Haley/Hayley; civilian OSS, wartime directories and earlier work|No source ties a plausible spelling or namesake to this first and middle name and a period employer. No variant is adopted as a correction.
30|fbc94ad6-bbd4-5088-b1a0-9ce0c1bac143|Rollie J. Halfman|305|identity|Rollie J. and Rollie Joseph Halfman, military registers, Marquette, professional football and baseball|The 1934 contract report and 1938 Wausau roster remain earlier-work leads. The postwar Air Force register is not a verified comparison of the wartime protected field.
31|e2d167a3-45a3-584d-aa81-d7f08cab307f|Berenece M. Halfpap|305|archive|Berenece M., Berenice, Bernice and Halfpap; period work, newspapers and wartime records|A modern exact-name property result does not establish wartime identity or employment, and is not retained as evidence. Do not correct the printed given name.
32|ce75d1cd-fbfb-5ac3-adc7-13260f49d787|Alice Greenrid Hall|305|archive|Alice Greenrid Hall and Greenridge discovery variant; wartime civilian sources and earlier work|No independent bridge linked either name form to a pre-OSS role. Preserve Greenrid, not an inferred surname or corrected spelling.
33|f0d417bc-ac6f-5d98-8dad-ede27fa40363|Ardillia R. Hall|305|archive|Ardillia R., Ardillia and Ardelia variants; WWII civilian records and period occupation|Name variations without wartime corroboration do not support an earlier employer. Do not replace the given name with a namesake’s spelling.
34|8ccfcbb3-2baa-5c38-b5ee-c78b95de1015|Arthur David Hall|305|identity|Arthur David, Arthur D. and A. D. Hall in WWII records, engineering and employment|The different Arthur Hall engineers and officers did not supply the necessary two corroborators. No field of work inferred.
35|c9829684-26c2-5e43-ab61-066931cd7d04|B. Homer Hall|305|archive|B. Homer, Homer B. and Homer Hall, period directories and OSS context|Homer-first or wholly uninitialed directory listings do not corroborate the unusual indexed name order. No institutional job established.
37|11bb9764-6f24-56e4-83b0-9d173a2a0944|Emily R.H. Hall|305|archive|Emily R.H., Emily R. H., Emily Hall, wartime civilian lists and period occupations|No result corroborated both initials or linked the person to an earlier institution. Do not expand the initials or conflate another Hall.
38|8d2d13a6-1ec5-5cd9-974d-db294622e948|Enid F. Hall|305|identity|Enid F., Enid Hall, Allied/civilian wartime listings and earlier jobs|Different-initial or much later mentions are not proof of identity. No country or employer is adopted.
39|cc7b80d7-2cdc-588e-96a7-e992a682168b|Evelyn K. Hall|305|identity|Evelyn K., Evelyn Hall and E. K. Hall, war service and dated employment|Uninitialed or different-initial directories lack a wartime bridge. No public candidate given a company or role.
40|04caf4fb-83a6-5b9a-a15d-df346adf8efc|Forrest L. Hall Jr.|305|identity|Forrest L., Forrest/Forest and dropped-suffix searches; war service, earlier job and period records|No two markers corroborate any period contact or work. Later military or modern results are not applied; the suffix remains material.
41|64cf91ca-ca63-5b7b-a4a5-dfd02ac6e10b|Frances B. Hall|305|identity|Frances B., Frances/Francis Hall, name variants, OSS civilian and dated work|Common-name near matches and war-related archive terms do not connect an earlier employer to this particular index record.
42|95162168-987a-59ab-8aeb-09d2935262e2|Glen Cuthbert Hall|305|identity|Glen Cuthbert, Glenn Cuthbert and G. C. Hall; WWII and period work|Full-name searches did not bridge this filing to an earlier employer. Preserve Glen Cuthbert separately from Glenn F.; neither variant nor Army occupation transferred.
45|3deb4f4d-9508-542c-8db9-783210132fa3|Helen S. Hall|305|identity|Helen S. and Helen Hall, period company directories, wartime assignments and institutional sources|A 1941 North Carolina directory names a company officer with the same initials; no independent record ties her to this common-name OSS filing. The company is not attributed."""


def build():
    sources = [dict(item, key=P + key, access_date=DATE) for item, key in zip(official(), ("index", "army", "tech", "code"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 304–305", locator="Printed PDF p. 188")
    sources[3].update(locator="Physical PDF pp. 170, 171, 172 and 174; civilian occupation groups")
    def src(slug, url, title, creator, publisher, date, locator, quality, **extra):
        return dict(source(P + slug, url, title, creator, publisher, date, locator, quality), access_date=DATE, **extra)
    sources.extend((
        src("dart-dir", "https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory", "Dartmouth War Directory",
            "Dartmouth Alumni Magazine", "Dartmouth College", "1943-08", "Class of 1944 list: Ritchie, Haiden, AUS", B),
        src("dart-photo", "https://archive.dartmouthalumnimagazine.com/article/1944/8/1/round-the-giridled-earth", "’Round the Girdled Earth",
            "Dartmouth Alumni Magazine", "Dartmouth College", "1944-08", "Caption identifies Haiden Ritchie, class of 1944, in Egypt", B),
        src("dart-obit", "https://archive.dartmouthalumnimagazine.com/article/1998/9/1/deaths", "Deaths: Haiden Ritchie ’44",
            "Dartmouth Alumni Magazine", "Dartmouth College", "1998-09", "Haiden Ritchie ’44, student roles and OSS service", C),
        src("sf-obit", "https://www.sfgate.com/news/article/OBITUARY-Haiden-Ritchie-3310582.php", "Obituary: Haiden Ritchie",
            None, "San Francisco Chronicle", "1998-02", "College-to-OSS sequence and later advertising career", C),
        src("usc", "https://vha.usc.edu/testimony/53476", "George Haig interview, testimony 53476", "George Haig",
            "USC Shoah Foundation Visual History Archive", None, "Name at birth and interview identity; metadata only", B, archival_identifier="VHA testimony 53476"),
        src("usc-guide", "https://www.teachingwithtestimony.com/sites/default/files/resources/TeachingWithTestimony-MS_Activity-Reconciliation_Healing.pdf",
            "Teaching with Testimony: Reconciliation and Healing", None, "USC Shoah Foundation educational materials", None,
            "Printed p. 8: George Haig biographical introduction, return to New England, civilian roles and wartime service", B),
        src("wicc", "https://www.worldradiohistory.com/Archive-Station-Albums/WICC-Bridgeport-CT-1940-B.pdf", "WICC Bridgeport–New Haven station booklet",
            "WICC", "World Radio History, scanned station album", "1940", "Radio Programs and Personnel: The Desert Raider, author credit and reserve grade", C),
        src("ararat", "https://tert.nla.am/archive/NLA%20AMSAGIR/Ararat%20AGBU/1980/3_ocr.pdf", "Rugs and Rebels", "Lowell Thomas",
            "Ararat Quarterly; National Library of Armenia digital copy", "1980", "Vol. XXI, no. 3, pp. 9–10, artist and rug dealer in New Haven; reprint", C),
        src("byu", "https://archives.lib.byu.edu/agents/people/6998", "Hales, Delbert R. (Delbert Ray), 1916–1969",
            "L. Tom Perry Special Collections", "Harold B. Lee Library, Brigham Young University", None,
            "Biographical paragraphs on prewar study, January 1942 Army entry and first OSS posting", B),
        src("diary", "https://archives.lib.byu.edu/repositories/14/resources/1265/inventory", "Delbert R. Hales missionary journal",
            "Delbert R. Hales", "L. Tom Perry Special Collections, Brigham Young University", "1936–1938", "MSS SC 3011, folders 1–2, finding aid only", B,
            archival_identifier="MSS SC 3011"),
        src("mission", "https://history.churchofjesuschrist.org/chd/individual/delbert-ray-hales-1916?lang=en", "Delbert Ray Hales",
            "Church History Library", "The Church of Jesus Christ of Latter-day Saints", None,
            "Missionary register, vol. F p. 126 line 546; German-Austrian and East German mission assignments", B),
        src("hainaut-shd", "https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/ir_pdf/ir-1232266.pdf",
            "Dossiers individuels de personnel", "Service historique de la Défense", "Ministère des Armées", None,
            "Émile Louis Hainaut entry; case file not consulted", A, archival_identifier="AC 21 P 257544"),
        src("hainaut-60", "https://www.resistance60.fr/h", "Hainaut, Émile Louis", None, "Résistance 60", None,
            "Dated biography, prewar trade and WWII activity; near-name lead only", C),
        src("halfman-mu", "https://epublications.marquette.edu/bachelor_essays/603/", "Defensive Football", "Rollie Joseph Halfman",
            "Marquette University Libraries", "1934", "Bachelors’ Theses 603; first, middle and last name", B),
        src("halfman-gb", "https://www.packershistory.net/1934packers", "1934 Packers: contemporary newspaper transcriptions", None,
            "Packers History", None, "May 25 dispatch on Rollie Halfman’s signed contract; transcription, not a surviving pay record", C),
        src("halfman-wausau", "https://www.statscrew.com/minorbaseball/roster/t-wl15286/y-1938", "1938 Wausau Lumberjacks roster", None,
            "Stats Crew", None, "Rollie Halfman roster line, earlier-work lead only", C),
        src("halfman-usaf", "https://www.ibiblio.org/hyperwar/AMH/USAF/AirForce_Registers/1955.pdf#page=132",
            "U.S. Air Force register, 1955", "Air Adjutant General", "HyperWar historical scan", "1955",
            "Physical pp. 132 and 397, exact-name rows; no exact match of indexed protected field", A),
    ))
    organizations = [
        dict(key=P + slug, organization_id=oid, canonical_name=name, historical_name=hist, organization_type=kind,
             sector=sector, city=city, state_or_region=region, country="United States")
        for slug, oid, name, hist, kind, sector, city, region in (
            ("dartmouth", "876621b2-b018-55a7-800e-242fe98b2deb", "Dartmouth College", "Dartmouth College", "college", "academia_and_research", "Hanover", "New Hampshire"),
            ("army", "28a26f92-78af-5a1a-9c09-a843eb5975b4", "United States Army", "U.S. Army", "military service", "military", None, None),
            ("wicc", None, "WICC", "WICC", "radio station", "journalism_and_media", None, "Connecticut"),
            ("byu", None, "Brigham Young University", "Brigham Young University", "university", "academia_and_research", "Provo", "Utah"),
            ("church", None, "The Church of Jesus Christ of Latter-day Saints", "The Church of Jesus Christ of Latter-day Saints",
             "religious organization", "labor_nonprofit_and_religion", "Salt Lake City", "Utah"),
        )
    ]
    claims, affiliations, people, attempts = [], [], [], []

    def ref(slug, locator=None, context=False):
        return dict(source_key=P + slug, locator_override=locator, support_type="context_only" if context else "supports")

    def record(row, pid, name, box, status, identity, match, query, note, n, action, reject=None, **extra):
        manual = extra.pop("manual_review_required", identity not in {"confirmed", "high_confidence"} or status == "needs_temporal_review")
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=match, research_status=status, next_action=action,
                           archival_review_priority="high", manual_review_required=manual, **extra))
        attempts.append(dict(key=P + f"review-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Index p. 188/{row}, Box {box}: "{name}"; {query}.', query_variant_type="institutional_period_archive_earlier_work_review",
                             attempt_number=1, started_at=DATE + "T11:27:00-05:00", completed_at=DATE + "T11:33:00-05:00", outcome="source_reviewed",
                             sources_reviewed=n, research_notes=note, candidate_sources_rejected=int(bool(reject)), rejection_reasons=reject,
                             next_action=action, research_agent_version="before-oss-b1098-p188-close-v1"))

    def claim(row, pid, box, slug, match, statement, evidence, time, refs, *, conf="high", publication="published",
              quality=B, kind="identity", aff=None):
        claims.append(dict(key=P + slug, person_id=pid, affiliation_key=aff, claim_type=kind, claim_text=statement, evidence_paraphrase=evidence,
                           identity_match_assessment=match, match_notes=match, temporal_assessment=time, claim_confidence=conf, publication_status=publication,
                           source_quality=quality, sources=[*refs, ref("index", f"Printed PDF p. 188, row {row}, Box {box}", True)]))

    def aff(row, pid, box, slug, match, role, relation, statement, evidence, time, refs, *, org=None, found=None, conf="high",
            publication="published", quality=B, start=None, end=None, precision=None, city=None, country=None, identity="high_confidence",
            basis="documented_prewar", immediate=False):
        key = P + slug
        affiliations.append(dict(key=key, person_id=pid, organization_key=P + org if org else None, organization_name_as_found=found,
                                 relationship_type=relation, role_title=role, occupation=role if relation == "unknown" else None,
                                 identity_confidence=identity, pre_oss_temporal_basis=basis, start_date=start, end_date=end,
                                 date_precision=precision, city=city, country=country, immediate_pre_oss=immediate,
                                 claim_confidence=conf, source_quality=quality, publication_status=publication, research_notes=time))
        kind = "immediate_pre_oss_affiliation" if immediate else "occupation" if relation == "unknown" else "other_pre_oss_affiliation"
        claim(row, pid, box, slug, match, statement, evidence, time, refs, conf=conf, publication=publication, quality=quality, kind=kind, aff=key)

    for row, pid, name, box, _, date, code, page, role, match, note in ARMY:
        aff(row, pid, box, f"army-{row}", match, role, "unknown",
            f"The {date} Army entry records this civilian category: {role}.", f"Army category {code}. {note}",
            "The date identifies the Army observation and does not establish a complete work interval or the first OSS assignment.",
            [ref("army", f"Army entry {date}; protected field withheld"), ref("code", f"Physical PDF p. {page}, category {code}"), ref("tech", context=True)],
            conf="medium", publication="publish_qualified", quality=A, start=date, end=date, precision="Army-entry observation only",
            basis="temporal_relation_uncertain", identity="confirmed" if pid == HALES else "high_confidence")
        if pid != HALES:
            record(row, pid, name, box, "occupation_only_found", "high_confidence", match,
                   f"Army entry and official codebook; exact and available name variants, WWII and earlier {role} employer searches",
                   note, 4, f"Review Box {box} for the earlier employer and date-bounded OSS chronology.", manual_review_required=row == 12)

    aff(4, RITCHIE, 304, "ritchie-dartmouth", RITCHIE_MATCH, "student; student publication and theater publicity roles", "student",
        "Haiden Ritchie attended Dartmouth College before his documented wartime OSS service.",
        "The wartime directory places him in the class of 1944. Dartmouth’s later notice describes a student literary magazine and theater publicity work, without employment terms.",
        "The class year is not an exact graduation or departure date. Although the obituary sequences college before OSS, the 1943 Army listing leaves the exact college-to-service transition open.",
        [ref("dart-dir"), ref("dart-obit"), ref("sf-obit"), ref("dart-photo", context=True)], org="dartmouth", found="Dartmouth College",
        precision="Class of 1944; exact attendance and degree dates unknown", city="Hanover", country="United States")
    aff(4, RITCHIE, 304, "ritchie-army", RITCHIE_MATCH, "Army service recorded in 1943", "military_assignment",
        "Dartmouth’s August 1943 war directory lists Haiden Ritchie under Army of the United States.",
        "The entry uses AUS. Dartmouth’s August 1944 photograph and later alumni notice independently place him in wartime service.",
        "An August 1943 Army observation does not date the first Army assignment or show whether he was already attached to OSS.",
        [ref("dart-dir"), ref("dart-photo", context=True), ref("dart-obit", context=True)], org="army", found="Army of the United States",
        conf="medium", publication="publish_qualified", start="1943-08", precision="Directory observation only", basis="temporal_relation_uncertain")
    record(4, RITCHIE, "Ritchie Haiden", 304, "needs_temporal_review", "high_confidence", RITCHIE_MATCH,
           "both name orders, Dartmouth’s war directory and photographs, wartime officer, and dated advertising work",
           "Correct the entity display only. College and Army are distinct; his later advertising work is not pre-OSS. Do not reuse the similar earlier officer Isaac Haiden Ritchie.", 5,
           "Review Box 304 and Dartmouth’s registrar or wartime records for degree, first Army assignment and OSS dates.", name_variants=["Ritchie Haiden", "Haiden Ritchie", "Haiden Dick Ritchie"])

    aff(6, HAIG, 304, "haig-wicc", HAIG_MATCH, "radio-program author", "professional_affiliation",
        "WICC broadcast a program credited to George Haig before his wartime OSS service.",
        "The station booklet credits him as the author of The Desert Raider and separately credits its radio adaptation. It does not specify wages, contract terms or employer.",
        "The station album is catalogued circa 1940, before the later wartime Army and OSS service described by USC. This is not a last-civilian-employer claim.",
        [ref("wicc"), ref("usc-guide", context=True), ref("usc", context=True)], org="wicc", found="WICC", start="1940",
        precision="Approximate station booklet date", quality=C, city="New Haven", country="United States")
    aff(6, HAIG, 304, "haig-reserve", HAIG_MATCH, "Army Reserve captain", "military_assignment",
        "WICC’s station booklet identifies George Haig as a U.S. Army Reserve captain.",
        "The program blurb gives the grade and reserve status. The educational profile separately describes later wartime entry into active Army service.",
        "This is a prewartime reserve observation; it does not establish a specific immediate predecessor unit or last paid civilian work.",
        [ref("wicc"), ref("usc-guide", context=True)], org="army", found="reserve corps, U.S. Army", start="1940",
        precision="Approximate booklet date only", quality=C)
    aff(6, HAIG, 304, "haig-trade", HAIG_MATCH, "art dealer and rug merchant", "unknown",
        "George Haig dealt in art and rugs in New England before his wartime return to the Army.",
        "The USC profile describes both occupations after he returned to New England. Lowell Thomas also describes the trade in New Haven.",
        "The sources put the work before the wartime Army return but do not name a company, establish self-employment, or date the final civilian employer.",
        [ref("usc-guide"), ref("ararat")], city="New Haven", country="United States", conf="medium", publication="publish_qualified")
    record(6, HAIG, "George Haig", 304, "occupation_only_found", "high_confidence", HAIG_MATCH,
           "George Haig and George Chamichian, oral history, 1940 WICC album, prior civilian trade and wartime Army/OSS",
           "The radio credit and earlier trade do not name a payroll employer. Reserve status is separate and does not indicate the exact Army-to-OSS transfer.", 5,
           "Check Box 304, USC testimony 53476 and prewar New Haven directories for a business or employer and dated transfer orders.",
           name_variants=["George Chamichian"])

    aff(24, HALES, 305, "hales-mission", HALES_MATCH, "missionary in Germany", "professional_affiliation",
        "Delbert R. Hales served as a missionary before returning to college and entering the Army.",
        "The Church History Library records a September 1936 appointment, a transfer from the German-Austrian to the East German Mission, and April 1939 release. BYU holds his missionary journal.",
        "The dated register is more precise than the retrospective BYU authority entry. No wages or employer status are inferred.",
        [ref("mission"), ref("diary"), ref("byu", context=True)], org="church", found="Church of Jesus Christ of Latter-day Saints",
        start="1936-09-16", end="1939-04-02", precision="Calendar dates of documented appointment and release", country="Germany", identity="confirmed")
    aff(24, HALES, 305, "hales-byu", HALES_MATCH, "college student", "student",
        "Delbert R. Hales studied at Brigham Young University after his mission.",
        "BYU describes his studies after the mission and the award of a bachelor’s degree in 1942.",
        "The graduation year may overlap his Army entry; exact matriculation and degree days are not established.",
        [ref("byu"), ref("mission", context=True)], org="byu", found="Brigham Young University", end="1942", precision="1942 degree, not a dated departure",
        city="Provo", country="United States", identity="confirmed")
    aff(24, HALES, 305, "hales-army", HALES_MATCH, "Army enlistment and assignment to OSS", "military_assignment",
        "Delbert R. Hales entered the OSS through the U.S. Army.",
        "BYU describes January 1942 enlistment and an initial OSS posting. The dated Army entry independently establishes the enlistment date but does not give OSS orders.",
        "The enlistment day is not the OSS start date. This affiliation is military and not a last civilian employer.",
        [ref("byu"), ref("army", "22 January 1942 Army entry; protected field withheld", True)], org="army", found="United States Army",
        basis="explicit_immediate", immediate=True, start="1942-01-22", precision="Army entry day only", identity="confirmed")
    record(24, HALES, "Delbert R. Hales", 305, "occupation_only_found", "confirmed", HALES_MATCH,
           "Delbert R. and Delbert Ray Hales; BYU and missionary archives, official Army entry, civilian occupation and theater employment",
           "Reports a broad coded actor occupation, earlier religious service and study, then Army-to-OSS pathway. No paid role, 1942 graduation day or postwar medical employer is assigned.", 6,
           "Check Box 305 for actual paid work, any theater appointment and dated first OSS orders.", name_variants=["Delbert Ray Hales"])

    for line in UNRESOLVED.splitlines():
        row, pid, name, box, style, query, note = line.split("|")
        row, box = int(row), int(box)
        action = f"Inspect Box {box} for a second corroborator, dated earlier work and employer or institutional affiliation."
        identity, count, match = ("ambiguous" if style == "identity" else "unresolved"), 1, note
        if row == 11:
            identity, count, match = "probable", 3, HAINAULT_LEAD
            action = "Consult Box 304 and compare any independently documented birthplace/unit against SHD case AC 21 P 257544 before attributing Hainaut’s role."
            claim(row, pid, box, "hainault-lead", match, "Émile Louis Hainaut is a possible near-name candidate.",
                  "A French archival inventory and regional biography identify Hainaut; neither refers to the indexed OSS filing.",
                  "The candidate’s prewar trade is dated relative to the war but cannot be applied to Hainault without an identity bridge.",
                  [ref("hainaut-shd"), ref("hainaut-60")], conf="low", publication="withheld_low_confidence", quality=C)
        elif row == 30:
            identity, count, match = "probable", 5, HALFMAN_LEAD
            action = "Compare Box 305 with a 1941 service application or wartime officer order and Marquette biographical file A-4.5/9/10 before adopting team employment."
            claim(row, pid, box, "halfman-lead", match, "A prewar professional sports career is an unassigned identity lead.",
                  "A contemporary news transcription reports a 1934 Packers contract and a historical roster lists a Rollie Halfman on Wausau’s 1938 team. The index linkage is unresolved.",
                  "Both activities predate wartime service; neither is assigned as the last civilian employer or as an employer for the indexed person.",
                  [ref("halfman-mu"), ref("halfman-gb"), ref("halfman-wausau"), ref("halfman-usaf", context=True)],
                  conf="low", publication="withheld_low_confidence", quality=C)
        record(row, pid, name, box, "needs_identity_review" if style == "identity" else "requires_archival_review",
               identity, match, query, note, count, action, reject=note if style == "identity" else None)

    decisions = [("candidate_match", item[4], "accepted", item[9]) for item in ARMY]
    display_decision = "display_name:" + json.dumps({"expected": "Ritchie Haiden", "replacement": "Haiden Ritchie"}, separators=(",", ":"))
    decisions.append(("person_entity", RITCHIE, display_decision, RITCHIE_MATCH + " Update the entity’s presentation only; keep the printed rows and original display recoverable."))
    return dict(bundle_version="batch-1098-p188-close-v1", reviewer=REVIEWER, sources=sources, organizations=organizations,
                affiliations=affiliations, claims=claims, person_updates=people, research_attempts=attempts), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows((kind, target, decision, rationale, REVIEWER, "batch-1098-close-v1") for kind, target, decision, rationale in decisions)
