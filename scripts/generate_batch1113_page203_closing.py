"""Close first reviews on printed p. 203 without resolving uncorroborated candidates."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1113_page203_opening import DATE

P = "b1113-p203-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page203-closing_batch-1113_2026-11-29.json"
B = "B_authoritative_institutional"
C = "C_reputable_contemporary_or_scholarly"
D = "D_correlative_or_secondary"
HENG = "782ebc6b-1a81-5f9e-85a1-68c856978636"
HENG_ID = ("The OSS index files the distinctive surname and middle name as Henry Simon Hengshoon. "
           "The British SOE personnel catalogue uses Harry Simon Hengshoon, and the CIA exhibition identifies "
           "Harry 'Skittles' Hengshoon as a civilian with OSS Detachment 101. The two oral-history records "
           "corroborate that wartime identity. No spelling is substituted for the printed record.")
HENG_TIME = ("The oral-history finding aids identify him as a civilian in Burma at the invasion and describe "
             "his departure for India and jobs there separately from his OSS service. The descriptions are "
             "not the transcript or personnel forms: they do not name an employer, give an exact job date, "
             "or sequence Force 136 service relative to OSS.")

# Printed row, person ID, indexed name, identity disposition, reviewed query focus, review outcome, source keys.
REVIEWS = """2|5934c850-28fb-5971-bd4a-e1890594d392|James C. Hempe|unresolved|James C / James Hempe; Easton obituary index and wartime Army employment|Easton's 1943 index lists James H. Hempe and a separately initialed serviceman, not the C initial. No Army name-field candidate supplies an independent match.|army east
3|69c61be7-89cc-54f2-9ffd-be7f7b436890|D.C. Hemphill|probable|D. C. / DC Hemphill; Private, WWII Army and civilian occupation|One Army record agrees on the unusual initials and the private grade in June 1943. Its identifier does not agree with the shorter indexed field even under the tested padding and end-overlap hypotheses. Do not transfer the civilian code or expand the initials.|army
6|8501c361-666a-5b11-98ea-84a7935376b4|Jim W. Hemstreet|unresolved|Jim W / James W Hemstreet; military records, wartime newspapers and occupational terms|The wartime John S. Hemstreet record has a different given name and initial. The exact printed Jim W. does not appear in the Army name comparison; James is a search expansion only.|army hemstreet
7|b2026dc3-96d6-582d-9dbb-92d56e41499d|Raymond Hendershot|ambiguous|Raymond Hendershot / Hendershott; First and Second World War service and civilian jobs|The Ontario County account concerns Raymond L. Hendershott's 1917–19 Army service. The six similar Army rows have no matching protected field and do not establish the indexed Raymond's earlier job or unit.|army ontario
8|8f51f022-17a2-55b5-b4fc-fd53029d43b8|Alberta Henderson|probable|Alberta Henderson; government office, occupational and period newspaper searches|A 1944 marriage notice records Alberta Henderson Towers in Pennsylvania but supplies no OSS link or employer. The wartime setting alone does not identify this profile.|army alberta
10|e5a5f6c1-d1b4-5c49-aed2-e40af44a548b|Charles P. Henderson|ambiguous|Charles P / Charles Henderson; wartime military and civilian work|The Army bulk file gives four name-field candidates at different dates with no protected-field match. No job from those candidates or later biographies can be assigned.|army
11|2040edc1-292d-5280-9a39-a45836837e06|David R. Henderson|ambiguous|David R Henderson, wartime government, Army and civilian employment|Two Army entries agree on printed name parts but differ in date and occupation, and the index offers no separate identity field to choose between them. A modern commentator's account of a different World War II veteran is not biographical evidence about the index person.|army
12|36a1f47b-7adb-527d-884f-88221b502697|Edward O. Henderson|probable|Edward O Henderson; wartime work, Army entry and veteran notices|The one Army name-field hit is March 1946, after the OSS was abolished, with no protected-field match. Neither it nor a name-only Montana lead identifies an earlier role.|army
13|82d7c108-7801-59ec-9c02-dd0dc570cc62|Henry G. Henderson|ambiguous|Henry G Henderson; WWII Army rosters and civilian work|Two Army rows agree on basic name parts but differ in entry date and civilian classification. No printed protected field or second career detail distinguishes them.|army
14|70b2401b-d249-5035-8d76-0bad54c87195|John W. Henderson|ambiguous|John W / John William Henderson; WWII personnel and occupational searches|The Army comparison returned 54 rows agreeing on the name parts. The county and veteran leads are not specific to this filing, which has a different middle initial from the adjacent John R. entry.|army
15|6eeda557-892e-5706-842f-282ec8d5abd6|John R. Henderson|ambiguous|John R Henderson; wartime Army, government and civilian work|The Army comparison returned 27 rows agreeing on the name parts and none matches the printed shorter protected field. The adjacent John W. filing is not a usable identity bridge.|army
16|2d4bcca1-ace4-5dd4-b91d-c5339cae97c9|Malcolm Henderson|probable|Malcolm Henderson; British Army, Intelligence Corps, London Gazette and CIA Reading Room|The 1947 Gazette names a temporary British lieutenant-colonel of this name in the Intelligence Corps. The OSS index agrees on name, lieutenant-colonel grade and British Army note, but the Gazette postdates OSS. A 1949 CIA entry about a Dr. Malcolm Henderson does not supply the earlier posting or prove those two records identify one person.|gazette colby
19|65efd9e8-2944-53a2-8905-0062c844572c|Walter Hendrich|unresolved|Walter Hendrich; WWII German-language newspaper, Army and OSS searches|A German wartime memorial has the same spelling and a wartime date, but the index supplies no corroborating nationality, birth year, or relationship to that entry. No service or occupation is transferred.|army vechta
20|517d209d-de00-5399-8704-fbdb69695055|Mildred E. Hendricks|unresolved|Mildred E / Mildred Elizabeth Hendricks; Women’s Army sources and historical newspaper searches|The Lewis County museum lists Mildred O. Hendricks; the different initial prevents assignment. The local North Carolina name lead does not supply an OSS link. No WAC membership or earlier work is established.|army lewis
25|b4a7a79b-f1d3-51a5-bb2e-7ce46ef7e460|Marjorie D. Hendrix|unresolved|Marjorie D / Marjorie Hendrix; WAC, newspapers and occupational searches|The accessible Charlotte obituary is for Marjorie Jeanette Hendrix, not a match on the middle name. No dated role or WAC documentation links to the indexed Marjorie D.|army charlotte
26|4318808e-ebd2-5ab6-a26d-3bfc1eb95459|Charles Hendry|ambiguous|Charles Hendry; WWII, British files and independent employment searches|Two Army name-field hits do not match this shorter printed protected field. A British file for George Ballantyne Hendry and a wartime Australian entry surnamed Ross are not substitutes; this Charles Hendry filing stays separate.|army
27|f935b164-8085-5a88-b541-0f8e574bf29a|Charles Hendry|ambiguous|Charles Hendry; WWII British and American archive searches|This second filing has no private field to compare with the first filing or either Army name-field lead. Do not carry over the other jacket's details or select either candidate job.|army
32|782ebc6b-1a81-5f9e-85a1-68c856978636|Henry Simon Hengshoon / Harry Simon Hengshoon / Skittles|high_confidence|Distinctive surname, Harry Simon, OSS Detachment 101, SOE and oral histories|Official U.S. and UK records support the Harry Simon variant and civilian wartime context. The two interview guides identify wartime evacuation and jobs in India without naming an organization or ordering a transfer into OSS.|uk cia coph eisen burma
34|b58bee75-00d3-5d0c-bb0a-c629674b7a05|Lucille C. Henke|unresolved|Lucille C Henke / Lucille Henke; WAAC and occupational newspaper searches|A 1984 Ohio newspaper lists a same-name local committee member without the middle initial or an OSS-era link. No civilian work or WAC service is transferred.|army ohio
35|ce661373-8d5a-5cfc-b6aa-7ea02da5dc09|Richard Henry Henke|unresolved|Full middle name, Richard H Henke; military archive and civilian employment searches|The official Army Staff name list describes Georg Henke, and the Vietnam memorial names Richard Arthur Henke. Neither identifies the full indexed name; no exact Army name-field entry was found.|army rg319
38|4a94d871-7178-5146-802a-509d423e3d8a|Benjamin J. Henley Jr.|probable|Suffix and Benjamin J. Henley; Army bulk source, wartime veteran and occupational searches|One 1941 Army row agrees on given name, surname and middle initial, but not the printed protected field under any attempted comparison. The name evidence alone does not attribute its civilian classification.|army
39|24104e00-7032-5182-aae6-c911c136537e|John C. Henley III|probable|Exact suffix John C Henley III; Birmingham reporting, publishing and wartime work|The Birmingham Historical Society journal names a same-name person with suffix; later records are not evidence of 1940s publishing employment. Neither of two Army name-field matches agrees with the printed protected field.|army birmingham
42|bd4b8ea4-1045-56a8-a201-cd4571538378|James T. Hennessey|unresolved|Major James T. Hennessey / Hennessy; wartime military and civil roles|The Army bulk file is not a comprehensive commissioned officer register and gives no exact name-field hit. A contemporary record for James J. Hennessey in the Navy refers to a different initial and rank. Major does not establish the preceding unit.|army abmc
44|d3b62c8a-dd46-56f1-abed-9bc64b4e5f1d|Mary Teresa Hennessey|probable|Mary Teresa / Theresa Hennessey and Hennessy; U.S. college leads and wartime government employment|The Delta Zeta magazine lists the same full name with a 1934 class notation, but no OSS link, dated job or wartime affiliation. The educational lead is not published as student status or an employer.|army deltazeta"""


def build():
    index, army, *_ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 326–327",
             locator="Printed p. 203, Boxes 326–327", rights_notes="All printed names and separate filings are retained; protected fields remain private."),
        dict(army, key=P+"army", access_date=DATE,
             locator="Official ASNEF.FIN.DAT, complete name-field and tested short-field comparison; review findings only"),
    ]
    specs = (
        ("east", "https://eastonpl.org/ObitPDF/1943.pdf", "Obituary Index 1943", "Easton Area Public Library", None, "Hempe entries in H section", B),
        ("hemstreet", "https://interment.net/data/netherlands/netherlands-american-cemetery/records-h-i.htm", "Netherlands American Cemetery: surnames H–I", "Interment.net, transcription of American Battle Monuments Commission records", None, "Entry for John S. Hemstreet", D),
        ("ontario", "https://www.ontariocountyny.gov/DocumentCenter/View/11955/B-WWI-Vet-Burials-Canandaigua", "World War I veteran burials: Canandaigua", "Ontario County, New York", None, "Hendershott, Raymond L.; cited state military abstract", B),
        ("alberta", "https://eservice.pwcgov.org/library/digitallibrary/News-Archive/MJ-1940-1948/MJ_1944_0120.pdf", "The Manassas Journal, January 20, 1944", "The Manassas Journal; Prince William Public Libraries digital archive", "1944-01-20", "Wedding notice mentioning Alberta Henderson Towers", C),
        ("gazette", "https://www.thegazette.co.uk/London/issue/38122/supplement/5353/data.pdf", "Supplement to the London Gazette, 14 November 1947", "The London Gazette", "1947-11-14", "Issue 38122, printed p. 5353, Malcolm Henderson, Intelligence Corps", A),
        ("colby", "https://www.cia.gov/readingroom/docs/1949-09-01.pdf", "Director’s daily diary, September 1949", "Central Intelligence Agency Reading Room", "1949-09", "Tuesday, 20 September 1949, Atomic Energy Commission contact note", A),
        ("vechta", "https://www.offizialat-vechta.de/fileadmin/user_upload/Download/DasOffi/Archiv/Bether_Gedenkbuch.pdf", "Bether Gedenkbuch", "Bischöflich Münstersches Offizialat, Vechta", None, "Hendrich, Walter entry", B),
        ("lewis", "https://lewiscountymuseum.org/education/obituary-database/h/", "Obituary database: H", "Lewis County Historical Museum", None, "Entry for Mildred O. Hendricks", B),
        ("charlotte", "https://www.dignitymemorial.com/obituaries/charlotte-nc/marjorie-hendrix-9444544", "Obituary of Marjorie Hendrix", "Forest Lawn West Funeral & Cremation Service", "2019", "Biographical heading, Marjorie Jeanette Hendrix", D),
        ("uk", "https://discovery.nationalarchives.gov.uk/details/r/C13385795", "Harry Simon Hengshoon: Special Operations Executive personnel file", "The National Archives, Kew", "1939–1946", "HS 9/694/6, C13385795; catalogue description, open at Kew; file not examined", A),
        ("cia", "https://www.cia.gov/static/Official-OSS-Exhibition-Catalogue.pdf", "OSS: Legacy of Espionage and Innovation", "Central Intelligence Agency Museum", None, "Behind Japanese Lines, Harry 'Skittles' Hengshoon attribution", A),
        ("coph", "https://coph.fullerton.edu/collections/OHP_18_OSS%20Finding%20Aid.pdf", "OSS in World War II: Oral history finding aid", "Lawrence de Graaf Center for Oral and Public History, California State University, Fullerton", "1995-11-04", "OH 2470, Harry 'Skittles' Hengshoon interview by Heidi Vion; abstract and 30-page transcript description", B),
        ("eisen", "https://www.eisenhowerlibrary.gov/sites/default/files/finding-aid/Video%20Oral%20History%20WWII%20finding%20aid.pdf", "Video oral history of World War II participants and witnesses", "Dwight D. Eisenhower Presidential Library, National Archives", "2001-08-30", "EL-VOH-WWII-154, Harry 'Skittles' Hengshoon; civilian in Burma, Japanese invasion and OSS", A),
        ("burma", "https://burmastarmemorial.org/archive/membership-records/h/h-3501-3700/1440640-hengshoon-harry-s-h362185", "Harry S. Hengshoon membership record", "Burma Star Memorial Fund", "1985", "H/3621/85, listed service; chronology not specified", D),
        ("ohio", "https://s3.amazonaws.com/archives.minsterhistoricalsociety.com/newspapers/1975%20to%201984%20-%20The%20Community%20Post/1984/01%201984%20Community%20Post%20Jan%2026.pdf", "The Community Post, January 26, 1984", "The Community Post; Minster Historical Society digital archive", "1984-01-26", "Printed p. 13, local committee notice", C),
        ("rg319", "https://www.archives.gov/iwg/declassified-records/rg-319-army-staff/personal-name-files.html", "Records of the Army Staff: personal name files", "National Archives and Records Administration", None, "H section, index entry for Georg Henke", A),
        ("birmingham", "https://birminghamhistoricalsociety.com/wp-content/uploads/2020/02/journal_v6n1.pdf", "Birmingham Historical Society Journal, Volume VI Number 1", "Birmingham Historical Society", None, "Membership roster, John C. Henley III", B),
        ("abmc", "https://www.interment.net/data/philippines/manila-american-cemetery/surnames-h.html", "Manila American Cemetery, surnames H", "Interment.net, transcription of American Battle Monuments Commission records", None, "James J. Hennessey, U.S. Naval Reserve", D),
        ("deltazeta", "https://www.deltazetaarchive.org/wp-content/uploads/2019/03/Autumn_1964.pdf", "The Lamp of Delta Zeta, Autumn 1964", "Delta Zeta", "1964", "Alumnae listing, Mary Teresa Hennessey, class notation 1934", B),
    )
    sources.extend(dict(source(P+k, url, title, None, repo, date, loc, tier), access_date=DATE)
                   for k, url, title, repo, date, loc, tier in specs)
    people, attempts, claims, affiliations = [], [], [], []

    def ref(key, locator=None, support="context_only"):
        return dict(source_key=P+key, locator_override=locator, support_type=support)

    def claim(row, pid, kind, statement, note, refs, tier, confidence, publication, *, key=None, identity=None, timing=None):
        claims.append(dict(key=P+f"claim-{row}-{kind}", person_id=pid, affiliation_key=key, claim_type=kind,
                           claim_text=statement, evidence_paraphrase=note, identity_match_assessment=identity or note,
                           temporal_assessment=timing or "No earlier role is attributed to an unbridged candidate.",
                           source_quality=tier, claim_confidence=confidence, publication_status=publication,
                           match_notes=identity or note, sources=refs))

    for line in REVIEWS.splitlines():
        row, pid, name, identity, search, note, keys = line.split("|")
        row = int(row)
        box = 326 if row <= 6 else 327
        index_ref = ref("index", f"Printed p. 203/{row}, Box {box}")
        refs = [index_ref, *(ref(k) for k in keys.split())]
        status = "needs_identity_review" if identity in ("probable", "ambiguous") else "requires_archival_review"
        next_action = f"Examine Box {box}, printed p. 203/{row}, for the application, identity and dated pre-OSS chronology."
        next_action += {
            3: " Compare the exact printed short field with the Army jacket before assigning any trade.",
            14: " Compare both John Henderson jackets and retain W and R separately.",
            15: " Compare both John Henderson jackets and retain W and R separately.",
            16: " Check British Intelligence Corps appointments and the liaison jacket; do not infer a prewar role from the 1947 notice.",
            26: " Compare both Charles Hendry jackets without assuming duplication.",
            27: " Compare both Charles Hendry jackets without assuming duplication.",
            32: " Request the OH 2470 transcript, EL-VOH-WWII-154 interview and HS 9/694/6; locate RG 226 E 190, Box 38, Folder 46, and compare start dates.",
            42: " Use an officer register or military personnel jacket, not a negative enlisted-file result.",
            44: " Trace the Delta Zeta chapter record and the wartime employment application.",
        }.get(row, "")
        update = dict(person_id=pid, identity_status=identity, identity_evidence=HENG_ID if row == 32 else note,
                      research_status="needs_temporal_review" if row == 32 else status, manual_review_required=True,
                      archival_review_priority="high" if row in (3, 7, 14, 15, 16, 26, 27, 32, 42) else "medium",
                      next_action=next_action)
        if row == 32:
            update["name_variants"] = ["Harry Simon Hengshoon", "Harry S. Hengshoon", "Harry 'Skittles' Hengshoon"]
        people.append(update)
        rejected = {2: 1, 3: 1, 6: 1, 7: 1, 8: 1, 10: 1, 11: 1, 12: 1, 13: 1, 14: 1, 15: 1, 16: 1,
                    19: 1, 20: 1, 25: 1, 26: 1, 27: 1, 34: 1, 35: 1, 38: 1, 39: 1, 42: 1, 44: 1}.get(row, 0)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 203/{row}: "{name}"; NARA and CIA discovery; {search}.',
                             query_variant_type="page203_closing_targeted_sources", attempt_number=1,
                             started_at=DATE+"T19:28:00-05:00", completed_at=DATE+"T19:36:00-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=next_action,
                             research_agent_version=VERSION))
        if row in (14, 15, 26, 27):
            claim(row, pid, "identity", "The adjacent filings remain separate pending more identity evidence.",
                  note, refs, A, "medium", "publish_qualified")
        elif row not in (32,) and identity in ("probable", "ambiguous"):
            claim(row, pid, "identity", "The reviewed candidate does not establish a pre-OSS identification or affiliation.",
                  note, refs, A if "army" in keys.split() or row == 16 else B, "low", "withheld_low_confidence")
        if row == 32:
            claim(row, pid, "identity", "The indexed Henry Simon Hengshoon is also documented as Harry Simon Hengshoon.",
                  HENG_ID, [index_ref, ref("uk", support="supports"), ref("cia", support="supports"),
                            ref("coph"), ref("eisen")], A, "high", "published", identity=HENG_ID,
                  timing="Identity evidence includes wartime service and later life accounts, not an earlier employer.")
            key = P+"civilian-evacuation"
            affiliations.append(dict(key=key, person_id=pid, relationship_type="unknown",
                                     role_title="Civilian displaced from Burma to India",
                                     date_precision="During the wartime invasion of Burma; exact dates and job sequence not stated",
                                     pre_oss_temporal_basis="temporal_relation_uncertain", identity_confidence="high_confidence",
                                     source_quality=B, claim_confidence="medium", publication_status="publish_qualified",
                                     research_notes=HENG_TIME))
            claim(row, pid, "other_pre_oss_affiliation", "Oral-history descriptions record Hengshoon's wartime departure from Burma for India.",
                  HENG_TIME, [index_ref, ref("coph", support="supports"), ref("eisen", support="supports"), ref("uk"), ref("cia")],
                  B, "medium", "publish_qualified", key=key, identity=HENG_ID, timing=HENG_TIME)
    return dict(bundle_version=VERSION, reviewer="Before OSS page 203 closing researcher",
                sources=sources, organizations=[], affiliations=affiliations, claims=claims,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
