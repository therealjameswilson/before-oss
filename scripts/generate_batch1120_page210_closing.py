"""Replay the last 30 first reviews of printed index page 210."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1120-p210-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page210-closing_batch-1120_2026-11-29.json"
D = "D_correlative_or_secondary"

# A name count is a bounded discovery result, not an identity match or
# a negative finding from an original OSS jacket.
REVIEWS = """3|36474a40-273b-55e8-8832-6ff5f0feb7a0|Francis J. Hluboky Jr. / Francis J. Hluboky|0|ambiguous|An RCA employee newsletter names a Francis J. Hluboky as an automatic operator in 1950. That caption lacks Junior and says nothing about his start date. Army searching did not corroborate the full indexed name; the 1950 role is not backdated.|rca|Find a wartime entry with the suffix, and check any earlier factory tenure separately.
4|9c32cd7f-366f-5303-87e8-4ba60d6997c7|Charles E. Ho / Charles Ho|0|unresolved|Neither the exact Army name nor variants in wartime China and North American branch discovery corroborated this filing. The prefixed field is not a basis to infer RCAF service, nationality, or an alias.|-|Determine what the prefixed field denotes and locate the original wartime appointment or another attested spelling.
5|117ae1d1-a299-53af-b879-b5dab8dda039|Edith P. Hoag / Edith Hoag|0|unresolved|An indexed legal notice names Edith M. Hoag, not Edith P. Hometown, education, wartime employer and identity are not verified by surname-only notices.|-|Find a dated locality and attested middle name before further directory work.
6|5073345e-6f01-56a6-9de8-ed01f7792bda|John A. Hoag / John Hoag|0|ambiguous|A wartime newspaper identifies a Colonel John A. Hoag at WAAC training centers. The index gives no rank or protected comparison for this filing, and the newspaper does not mention OSS. The State Department register separately describes John Douglas Hoag, with a different initial. Neither service biography is assigned.|waac hoag-register|Compare commission or appointment orders and the original jacket before choosing a candidate.
8|d66a09f3-9bf9-5fe7-9486-c9e69721f0cd|Lt. Herbert C. Hoagland Jr. / Herbert Charles Hoagland Jr. / Herbert C. Hoagland|1|ambiguous|The nonmatching Army name lead cannot independently establish Junior or the lieutenant rank. A Leonia notice refers to Mrs. Herbert C. Hoagland's work; neither it nor the older Herbert C. Hoagland war-roll lead establishes Junior's own job.|leonia|Find an officer order linking the suffix and branch to the jacket; do not use a relative's job.
9|3c4f5cb9-1ebb-518d-9992-2b22e26e1a4f|2nd Lt. William Hoagland / William Hoagland|2|ambiguous|Two exact Army names are unlinked. The CIA book review names Paul Hoagland as the OSS medic, while the Library of Congress separately identifies Navy corpsman William V. Hoagland. Neither source corroborates this second lieutenant.|paul loc|Find a dated commissioning record and another identifier before assigning any prewar affiliation.
10|d7fb0e0d-aed3-5ba4-a2ea-0e4b8f2be7da|Capt. J. Hoar / Captain Hoar|0|unresolved|Initial and rank do not distinguish the British and American results in wartime discovery. The adjacent Nancy Hoar filing is separately listed and does not justify naming a relationship or expanding J.|-|Identify branch and full given name from the original order or jacket.
11|054411df-daa1-5285-b8b6-f15fe0f4f9e1|Lt. Nancy Hoar / Nancy Hoar|0|ambiguous|A newspaper retrospectively recounts a postwar flag presentation by Nancy Hoar of Arlington but does not identify a lieutenant or wartime employer. A later educator is another namesake and is not assigned to this filing. The index's administrative notation is not treated as a biographical finding.|sumter|Establish rank and branch independently, then verify start date and prewar occupation from the jacket.
12|4ca86c3a-ed44-53c7-a6eb-e55fc6ef3c05|Frank A. Hobbs / Frank Hobbs|1|ambiguous|One Army name comparison lacks a protected match. A cemetery record names a Frank A. Hobbs with World War I service, which does not independently link either record to this unnumbered OSS filing.|hobbs-cemetery|Require a locality plus second wartime identifier before using the name-only Army data.
13|510c4f0e-551c-5bb6-87c9-6fcd5ecbc684|Joan Hobbs / J. Hobbs|0|unresolved|No exact Army comparator was found. A wartime British SOE account names Joyce Hobbs, not Joan; civilian school and publication hits do not bridge the two names or establish employment for this filing.|joyce|Obtain documented name variants, locality and wartime appointment before attaching earlier work.
14|fa7a117d-43b1-5c11-866f-3bf344937975|Robert I. Hobbs / Robert Hobbs|1|ambiguous|An Army name-and-initial match has no equivalent protected field. RCAF and campus leads omit the exact initial or independent connection. The prefixed index value is preserved without treating it as a branch code.|-|Find the original meaning of the protected field and corroborate the name with dated orders.
15|14a7ad28-5de6-53f8-83ab-78511ed75fc7|William H. Hobbs / William Herbert Hobbs / William Hobbs|10|ambiguous|Ten exact Army name-and-initial comparators are unlinked. The Dartmouth biography dates the distinctively named geologist's wartime government consultations but does not link him to this OSS filing. His academic employment is not attached.|arctica|Obtain full legal name, birth year and wartime appointment from the jacket before selecting the geologist or a military namesake.
16|2091a1bc-f4e8-5715-bb0d-2427abf8f299|Roger O. Hober / Roger Hober|1|ambiguous|One exact Army name candidate has no independent link. A later tax opinion is not evidence of the name candidate's pre-OSS occupation or a second wartime identifier.|hober|Verify branch, locality and first OSS appointment independent of the postwar case.
18|9b731c30-6e83-5090-ab91-17a5b81a62e7|Alexander Hobert / Alex Hobert / A. Hobert|0|unresolved|No exact Army candidate was found. The local obituary returned for a wartime Hobert describes Melvin E., not Alexander. Similar names in reverse order are not accepted as aliases.|melvin|Check an original signature or expanded name and obtain a dated service or civilian record.
20|b1b60c0e-68da-5e6e-8283-2c18871da2cb|David L. Hobson / David Hobson|2|ambiguous|Two Army name-and-initial candidates have no protected link. The same name also appears in a biographical-file index next to other Hobsons, without enough detail to resolve the OSS subject.|hobson-index|Find two independent identifying details for this person before referring to a military or civilian career.
22|7fb3eaf5-00b3-53a5-a9e8-769bf89c5ae3|Selma Hochberg / S. Hochberg|0|unresolved|An institutional bulletin mentions a same-name person without a wartime job. Other schooling, wartime newspaper and archive hits did not corroborate OSS identity or employment. No institution is assigned.|-|Find a signed wartime appointment or independently attested spelling and locality.
23|69740c4e-f44b-5d11-8900-e8de32444273|Walter Hochschild / W. Hochschild|0|probable|A 1934 Congressional Record and the mining museum identify an American Metal Company executive. That career belongs to a strong same-name candidate, but neither source confirms the short protected index field or his connection to this OSS filing, and the separate Harold Hochschild must not be substituted.|metal congress|Check the original jacket and a wartime register for a second identifier before assigning the metal company.
26|f87ec50b-0da5-5b26-b1c8-a2e2a9d01409|John T. Hoddler / John T. Hodler / John Hoddler|0|unresolved|The protected field did not match an Army entry and the printed surname reads Hoddler. The earlier naval notice reads John Hodler and gives a distinct First World War case. The one-letter search variant is not established as the indexed person's name.|hodler|Confirm exact surname and branch from the jacket before following a Navy roster lead.
28|bd2192f6-ae75-535e-98ff-db054f0509c6|Gerald E. Hodge / Gerald Hodge|1|ambiguous|One Army name candidate has no protected corroboration. The national and local military results do not independently identify him, and Gerald Hodgson is a different surname. No civilian category assigned.|-|Find an expanded middle name and wartime locality or posting before selecting an Army record.
29|d1e528f3-1dbc-5fa1-ae58-896b6fe92384|James B. Hodge / James Hodge / J. B. Hodge|4|ambiguous|Four Army name-and-initial comparators have no compatible protected link. Wartime Hodge results include other middle initials and ranks; no earlier job can be assigned from a common name.|-|Verify the full protected field plus a second branch or assignment clue.
30|76b1fb9b-0bfe-595b-9e28-e452e6f25719|Victor Hodge / V. Hodge|0|ambiguous|An Aruba Esso News report describes a namesake's baseball play, not a job with the publisher. The New Zealand government notice lists Francis Victor Hodge. Neither source independently identifies the unnumbered OSS filing.|aruba nz|Check wartime locality and nationality; require explicit employment evidence rather than inferring it from sports coverage.
31|02aea46f-53ce-5ff7-b136-e544ed700388|Walter C. Hodge / Walter Hodge|2|ambiguous|Two exact Army name matches disagree with or lack the protected linkage. The uninitialed veteran notice cannot bridge the alternatives. Service, employer and civilian code are not assigned.|-|Verify the original field, start date and locality, not just the name and middle initial.
32|380f516b-8156-56ce-8c78-6fd863aff237|James R. Hodges / James Hodges / J. R. Hodges|12|ambiguous|Twelve Army name-and-initial comparisons produce no protected match. Branch and cemetery results include unlinked and differently middle-initialed men, including James O. Hodges; no choice is warranted.|-|Find two independent wartime identifiers before selecting a military or employer record.
33|bdab67cb-3696-561b-acf3-53c38a11d520|Madeline F. Hodges / Madeline Hodges|0|unresolved|No exact Army or dated employment match was established. The similarly named education and newspaper results lack the middle initial or a corroborating OSS appointment.|-|Verify formal name and wartime locality before pursuing education or government personnel files.
34|a9b67c3b-6446-54c8-b7b5-a7d90afe9b18|Mattie M. Hodges / Mattie Hodges|0|unresolved|The Florida service book mentions Mattie Hodges Lyle in a soldier's biography, not as a service member or employee. Census and newspaper namesakes lack a second identifying tie to the unnumbered OSS line.|florida|Obtain an attested full wartime name and appointment; do not borrow anyone else's employer or service.
35|d5488109-f8d2-5b35-9aab-20750640c15d|Polly H. Hodges / Polly Hodges|0|unresolved|A 1951 Kappa Kappa Gamma issue mentions a Michigan chapter member Polly Hodges without the middle initial. This is not dated pre-OSS attendance or work, and there is no Army name linkage.|kappa|Verify expanded wartime name and appointment before pursuing a college lead.
36|7375d704-8f59-5f92-a90e-025e6ef594f5|Paul W. Hodgins / Paul Hodgins|1|ambiguous|One exact Army name comparison lacks a protected match. A dated school listing names Paul Hodgins without the initial or an OSS link. The grade, school and civilian category are not inferred.|hodgins|Find a wartime locality and second independent identifier tied to the jacket.
37|e396e511-21a5-565f-bd36-34d328ba409d|William j. Hodin / William J. Hodin / William Hodin|1|ambiguous|The exact Army name does not match the protected index field. A 1947 patent filing names William J. Hodin and Ditto, Incorporated, but it does not identify the OSS person or document prewar employment.|patent|Check the printed middle initial and branch against the jacket, then seek a prewar company record.
41|6f6a2f60-0bbd-53fd-a1af-457b5f3d3b6a|Francis J. Hoehn / Francis Hoehn / Frank Hoehn|0|unresolved|Official military discovery included different Hoehn given names and no exact Army comparator. The later Washington namesake was not linked by a wartime appointment or independently verified occupation.|-|Identify military or civilian status, full given name and work locality from Box 339.
44|1107a292-c069-52b6-81c3-f28cdded68a7|T/Sgt William A. Hofacker / William A. Hofacker / William Hofacker|0|probable|The postwar Army register records a William A. Hofacker with a July 1942 service date. It does not bridge his later officer rank to this enlisted OSS filing or match the printed protected field. No earlier unit, job or commissioning before OSS is assumed.|army-register|Compare original enlisted field and commissioning paperwork; independently establish the date he first joined OSS."""

MATERIALS = (
    ("rca","https://www.worldradiohistory.com/ARCHIVE-RCA/RCA-Relay/50s/RCA-Relay-1950-12.pdf","RCA Relay, December 1950",
     "Radio Corporation of America","RCA; World Radio History digitization","1950-12","Broad Street Brevities; namesake caption after OSS",C),
    ("waac","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/a43fdef4-a8b6-438a-ada6-2e324ec020a0/content","The Munday Times, May 13, 1943",
     "The Munday Times","Texas Tech University Southwest Collection","1943-05-13","WAAC Fifth Training Center notice, Colonel John A. Hoag; no OSS link",C),
    ("hoag-register","https://archive.org/download/biographicregist1950unit/biographicregist1950unit.pdf#page=255",
     "Biographic Register of the Department of State, 1950","U.S. Department of State","U.S. Government Printing Office; Internet Archive digitization",
     "1950","Printed p. 237, left column; John Douglas Hoag, a differently initialed person",A),
    ("leonia","https://static1.squarespace.com/static/6818ee2734e8ca552691885f/t/698f7369c75fac7748a3b0f4/1771008873873/1943-07-16.pdf",
     "Leonia newspaper, July 16, 1943",None,"Leonia newspaper digitization","1943-07-16","Defence work notice names Mrs. Herbert C. Hoagland; not Junior's work",C),
    ("paul","https://www.cia.gov/resources/csi/studies-in-intelligence/volume-50-no-4/intelligence-officers-bookshelf/",
     "Intelligence Officer's Bookshelf, December 2006",None,"CIA Center for the Study of Intelligence","2006-12","Review of The OSS and Ho Chi Minh; medic is identified as Paul Hoagland",B),
    ("loc","https://www.loc.gov/item/afc2001001.93807/","William V. Hoagland Collection",None,"Library of Congress Veterans History Project",
     None,"Service History and memoir; William V. Hoagland, Navy corpsman, not an index identity bridge",A),
    ("sumter","https://eta.creativecirclecdn.com/sumter/files/20220722-193908-0723Binder1.pdf","The Sumter Item, July 23, 2022",
     "The Sumter Item","The Sumter Item","2022-07-23","Local history column, 1947–48 flag presentation item; no military role",C),
    ("hobbs-cemetery","https://www.interment.net/data/us/ny/suffolk/national/records-hoad-holk.htm","Long Island National Cemetery transcription",
     None,"Interment.net",None,"Frank A. Hobbs entry, World War I; no link to an OSS filing",D),
    ("joyce","https://soeinburma.com/females-in-the-far-east/","Females in the Far East",None,"SOE in Burma",None,
     "Biography headed Hobbs, Joyce; different first name",D),
    ("arctica","https://collections.dartmouth.edu/archive/text/arctica/diplomatic/EA15-35-diplomatic.html",
     "William Herbert Hobbs, Encyclopedia Arctica",None,"Dartmouth Library",None,
     "Biographical essay, government consultations and Greenland work; no corroborated OSS appointment",B),
    ("hober","https://www.leagle.com/decision/1982107144gwtcm10271867","Hober v. Commissioner",None,
     "U.S. Tax Court; published case reproduction","1982","Same-name later tax proceeding; no pre-OSS determination",A),
    ("melvin","https://ufdcimages.uflib.ufl.edu/AA/00/01/66/16/00406/07-06-2014.pdf","Charlotte Sun, July 6, 2014",
     "Charlotte Sun","University of Florida Digital Collections","2014-07-06","Obituary for Melvin E. Hobert, a differently named case",C),
    ("hobson-index","https://paperzz.com/doc/8169718/national-archives-national-personnel-records","National Archives National Personnel Records",
     None,"Paperzz document mirror",None,"Alphabetical list reads Hobson, David L.; no identity or employment linkage",D),
    ("metal","https://nationalminingmuseum.webflow.io/hall-of-fame/walter-hochschild","Walter Hochschild",None,
     "National Mining Hall of Fame and Museum",None,"Biographical entry; company career, no matched OSS appointment",B),
    ("congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1934-pt11-v78/pdf/GPO-CRECB-1934-pt11-v78-1-1.pdf",
     "Congressional Record, June 1934", "U.S. Congress","GovInfo","1934","American Metal Co. officers list; Walter Hochschild, assistant to chairman",A),
    ("hodler","https://jetty.klnpa.org/_flysystem/fedora/2023-08/B.S.N.S%20Quarterly%201916-1920.pdf",
     "Bloomsburg State Normal School Quarterly, 1916–1920",None,"Keystone Library Network",None,
     "First World War names list and naval reporting for John Hodler, a distinct spelling",C),
    ("aruba","https://ufdcimages.uflib.ufl.edu/CA/03/40/00/01/00883/CA03400001_00883.pdf","Aruba Esso News, September 26, 1941",
     "Aruba Esso News","University of Florida Digital Collections","1941-09-26","Sports page, Victor Hodge; does not identify the team member's employer",C),
    ("nz","https://www.nzlii.org/nz/other/nz_gazette/1943/21.pdf","New Zealand Gazette, April 1, 1943",
     "Government of New Zealand","New Zealand Legal Information Institute","1943-04-01","Military appointments; Francis Victor Hodge",A),
    ("florida","https://worldwartwoveterans.org/wp-content/uploads/2021/09/Florida-book.pdf","Florida World War II service biographies",
     None,"World War Two Veterans digitization",None,"Arthur H. Lyle entry mentions Mattie Hodges Lyle, not her service or work",C),
    ("kappa","https://wiki.kkg.org/images/6/61/THE_KEY_VOL_68_NO_4_DEC_1951.pdf","The Key, December 1951",
     "Kappa Kappa Gamma","Kappa Kappa Gamma","1951-12","Polly Hodges, Michigan chapter; postwar educational context only",C),
    ("hodgins","https://core-docs.s3.amazonaws.com/documents/asset/uploaded_file/1139991/1951.pdf","School yearbook, 1951",
     None,"School yearbook digitization","1951","Alumni list; Paul Hodgins without middle initial",D),
    ("patent","https://patents.google.com/patent/US2565370A/en","U.S. patent 2,565,370","U.S. Patent Office",
     "Google Patents digitization","1951","Title page, William J. Hodin, filed March 1947; after OSS",A),
    ("army-register","https://www.govinfo.gov/content/pkg/SERIALSET-11631_00_00/pdf/SERIALSET-11631_00_00.pdf",
     "Official Army Register, Active List","Department of the Army","GovInfo",None,
     "William A. Hofacker's first page under HOF; postwar officer record with 1942 service date",A),
)


def build():
    index, army, *_ = official()
    sources = [
        dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Boxes 338–339",
             locator="Printed p. 210, original names and line order",
             rights_notes="Protected index fields are not reproduced."),
        dict(army, key=P+"army", access_date=DATE, locator="ASNEF.FIN.DAT; exact-name and protected comparisons, p. 210"),
    ]
    sources.extend(dict(source(P+k, url, title, author, repo, day, loc, q), access_date=DATE)
                   for k, url, title, author, repo, day, loc, q in MATERIALS)
    people, attempts = [], []
    for line in REVIEWS.splitlines():
        row, pid, name, hits, identity, note, checked, step = line.split("|")
        row, hits = int(row), int(hits)
        box = 338 if row < 40 else 339
        labels = [] if checked == "-" else checked.split()
        action = f"Review Box {box}. {step}"
        resolved = identity not in ("ambiguous", "probable")
        people.append(dict(person_id=pid, identity_status=identity, identity_evidence=note,
                           research_status="requires_archival_review" if resolved else "needs_identity_review",
                           manual_review_required=True, archival_review_priority="high" if not resolved else "medium",
                           next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=(f'Printed p. 210/{row}, Box {box}: "{name}"; wartime service/OSS and earlier work '
                                         f'discovery; {hits} unlinked Army name candidates; reviewed '
                                         f'{", ".join(labels) if labels else "index and Army comparator with candidate discovery"}.'),
                             query_variant_type="page210_focused_online_and_bulk_name_comparison", attempt_number=1,
                             started_at=DATE+"T23:02:47-05:00", completed_at=DATE+"T23:11:00-05:00",
                             outcome="source_reviewed", sources_reviewed=2+len(labels),
                             candidate_sources_rejected=len(labels), rejection_reasons=note if labels else None,
                             research_notes=note, next_action=action, research_agent_version=VERSION))
    return dict(bundle_version=VERSION, reviewer="Before OSS page 210 closing reviewer", sources=sources,
                person_updates=people, research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
