"""Record the 27 outstanding first reviews on printed p. 217."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1127-p217-closing-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 217 closing reviewer"
OUTPUT = ROOT / "research/evidence-page217-closing_batch-1127_2026-11-30.json"
JAYNE = "628b9721-4794-5939-936b-18a7c70bef1d"
HOSTIE = "99e7959b-b2dd-51b3-b9bf-8b07fad17cb4"
ANN = "067fa889-081e-54a4-b55c-ef42ddc732f6"
U, A1, P1, H = "unresolved", "ambiguous", "probable", "high_confidence"
ID, ARC, TIME = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
JAYNE_MATCH = ("The rendered Box 351 index prints Jayne House, Lt. The OSS service-awards compilation lists the same distinctive "
               "name, a first-lieutenant grade and WAC affiliation. The contemporary newspaper identifies Jayne House in the same wartime women's military pathway.")
HOSTIE_MATCH = ("Jan Hostie is a distinctive indexed name. The international award names Jan Frans Hostie as chair, and U.S. university "
                "archives separately list Jan Hostie in international-organization correspondence. Neither document establishes that the jurist is in Box 350.")
ANN_MATCH = ("The obituary expands the middle initial to Battie and explicitly identifies Ann Battie Horvitz's OSS service. "
             "It also identifies Vassar College but does not date her attendance or graduation relative to the start of OSS work.")

# Row, box, person, searched form, identity and research status, date/identity assessment, next check, viewed source keys.
REVIEWS = (
    (1,350,ANN,"Ann B. Horvitz; Ann Battie Horvitz; Ann Battie and Vassar wartime dates",H,TIME,ANN_MATCH,
     "Find a dated Vassar class record and compare it to the personnel appointment.",("ann",)),
    (2,350,"859e21f6-5eb9-5c1c-844b-ae7ede250ebc","Steve Horwath Jr.; Steve Horwath; Stephen Horwath and WWII",U,ARC,
     "The private Army comparison found no defensible card. Horwath and Horvath wartime records return different initials or lack Junior. No cross-spelling employment assignment is made.",
     "Compare Junior suffix and signed spelling with the original card; ask for the service branch and date.",("army",)),
    (3,350,"984a88e1-1954-53bd-a119-e3bfc10ce8fe","Irving Horwitz; exact OSS and 1940s occupation search",U,ID,
     "The index gives no middle initial or grade. The sources reviewed do not link a dated employer to the Box 350 individual.",
     "Obtain a second identifier such as middle name, grade, or wartime assignment before comparing occupational directories.",()),
    (4,350,"2ac7fe61-b98a-5a78-9cf3-bce7d11d39d9","Walter J. Horzempa; Walter Horzempa; wartime employment and Army Air Corps",A1,ID,
     "A Walter Horzempa obituary describes Air Corps service and a different memorial names Army service under the same given and family names. Neither establishes that the indexed middle initial or the specific assignment matches.",
     "Compare full middle name and wartime branch in the original file before choosing between the namesakes.",("horzempa",)),
    (8,350,HOSTIE,"Jan Hostie; Jan Frans Hostie; wartime government arbitration and agency searches",P1,ID,HOSTIE_MATCH,
     "Look for correspondence signed Jan Frans Hostie or an independent Belgian/U.S. service reference in the personnel folder.",("trail","wright","iwo")),
    (10,350,"c7571a35-9c1e-505f-9a68-d2b4aa5da026","Charles A. Hotaling; Charles Hotaling; 1940–44 occupation and military roster",A1,ID,
     "The New York 27th Infantry Division roster and cemetery leads show several Hotaling names or multiple Charles A. candidates. No service number or posting ties the index to one of them.",
     "Find a birth year, grade, or the OSS assignment before narrowing New York directory candidates.",("ny-roster",)),
    (11,350,"248d3503-f925-5e92-85ee-f0f33e54c38e","Robert T. Hotaling; Robert Hotaling; WWII service and occupation",A1,ID,
     "The T. is legible in the rendered source and differs from the nearby Robert P. second-lieutenant filing. No source establishes duplication or an earlier employer for the T. filing.",
     "Inspect the two Box 350 covers for signed initials and independent identification; keep separate.",("ny-roster",)),
    (12,350,"071e91ec-5d5f-53a0-8de4-4c4e699dc37c","Robert P. Hotaling; second lieutenant; Army Military Police and WWII posting",A1,ID,
     "A later Army publication identifies a lieutenant colonel Robert P. Hotaling, but the article does not link his earlier service to the second-lieutenant filing. Keep the T. record separate.",
     "Check the protected officer field against an Army register or the orders in the original personnel jacket.",("hotaling-army",)),
    (13,350,"42a047d5-143a-5c1a-9784-9f780f86d89c","Charles T. Hotchkiss; Charles Truman Hotchkiss; 1940–43 work and service",A1,ID,
     "The searches returned older Charles Truman Hotchkiss and different initials in wartime service indexes. A name-only occupational hit is not sufficient for the Box 350 row.",
     "Check the full middle name and dates before assigning a namesake's records.",()),
    (15,350,"2bc11f3c-c465-5e81-abf9-8bd67b1a7f73","Robert A. Hottell; Robert Hottell; wartime documents and civilian occupation",U,ARC,
     "The protected Army bulk check did not yield a defensible record. Exact-name modern results do not document the wartime identity; no later facts are imported.",
     "Use the original identifying field to check branch records, then search a dated civilian record.",("army",)),
    (16,350,"1b76938a-5e33-5790-805d-b1904886ba1c","William J. Hotz; W. J. Hotz; WWII occupation and OSS",A1,ID,
     "The rendered name cells say William and J., while the notes say no first n. This internal discrepancy is retained; the abbreviated or full name alone does not distinguish the person.",
     "Determine whether the note concerns the original file label; compare name-bearing sheets before merging any Hotz entry.",()),
    (17,350,"b82c5896-2b18-5c55-af4d-2f3aeafe6d1c","Edward L. Houchins; Edward Houchins; wartime Navy and electrical work",A1,ID,
     "A burial transcription gives a Navy record for an Edward L. Houchins; an oral-history guide describes a General Electric switchgear worker named Edward Houchins. Neither supplies a link between that employer and the indexed person.",
     "Get the file's full name and service branch, then compare the oral-history interview identification and original Navy record.",("houchins-ge","houchins-navy")),
    (20,351,"b8af15ab-a0b4-5870-8bed-8d3d3ce7683f","Lester, Dr. C. Houck; Lester C. Houck; medicine/dentistry, trade directories, 1942 state index",A1,ID,
     "The state index contains a same-initial name ending in 1942 and a society directory offers another name-only lead. The courtesy title does not date a practice or establish a profession for the indexed individual.",
     "Check the full name, specialty, and pre-June 1942 dates if a COI affiliation is suggested; do not infer it from the death index.",("houck-pa",)),
    (22,351,"d3ad2825-7ac9-5cdc-9d6b-22ef7b189314","Charles W. Houff; Charles William Houff; military author, dated Army occupation",A1,ID,
     "The protected field is not the standard eight-character Army enlistment comparison. A later Army-history author and a similarly named individual born after WWI are insufficient to identify this WWII filing.",
     "Check the record type and whether an officer register assigns the same number and name before using the later author listing.",("houff-author",)),
    (24,351,"2a9a4322-1f0a-5952-9035-fbf9d4ba0583","Margaret H. Houghteling; Margaret Houghteling; WWII employment and institutional records",A1,ID,
     "Searches find a Margaret Houghteling in contemporary records without the confirming middle initial, and similarly spelled Houghtaling entries. No household or surname match establishes an employer.",
     "Find complete middle or maiden name and posting date in Box 351, then read the named institutional correspondence.",("hought-alumni",)),
    (25,351,"efed0e40-535b-5d0c-ac55-3d218a557d9e","Augustus S. Houghton Jr.; Augustus Houghton; employment and service before 1945",U,ARC,
     "The source explicitly prints Junior. Discovery results for the broader Houghton family do not establish initials, service, and dates for an individual employer.",
     "Obtain the signed name and wartime branch before attaching any Houghton firm or occupation.",()),
    (26,351,"4ffe9776-de8d-53a0-b7e2-a4e52440092b","Charles Irving Houghton; Charles Irvine Houghton; insurance, canning and 1940 occupation",A1,ID,
     "One exact-name result is a person born during the war; a second lead uses the middle name Irvine in some documents and Irving elsewhere. Neither establishes a dated employer and the OSS identity together.",
     "Verify birth year and wartime posting from the file; only then inspect the underlying city and federal records.",()),
    (28,351,"bffe5594-e962-59f3-8ff3-dfc4ec77cc32","Lawson S. Houghton; Lawson Smith Houghton; wartime branch and earlier work",U,ARC,
     "A fuller-name discovery lead does not tie an employer or service date to the shorter protected index field. Another Lawson entry has a different middle initial.",
     "Check whether the protected field is an officer record, then match it to a full-name posting before seeking an employer.",()),
    (29,351,"fc077757-470c-50bd-9b98-d21b55a7d9f5","James Houldsworth; British and U.S. wartime registers, employment",A1,ID,
     "Published British records return other Houldsworth given names or have no OSS connection. Neither Allied military status nor a prewar job can be assigned merely from the surname.",
     "Check nationality, initials and unit in the folder before requesting a United Kingdom or U.S. service record.",("gazette",)),
    (32,351,"682868c8-3a0c-5684-bdb3-207258435ecd","Robert F. Houlihan; Captain; WWII Army registers and OSS roster",A1,ID,
     "The name and captain grade in the rendered index are clear. The state register does not supply the matching middle initial and private field together, and a later same-name legal record does not establish prewar practice.",
     "Compare the full protected officer field with an Army register; verify any original assignment before any recruiting-path claim.",("houlihan-ny",)),
    (35,351,JAYNE,"Jayne House; OSS lieutenant and awards; Red Cross and WAAC wartime press",H,"completed",JAYNE_MATCH,
     "Ask for the personal commissioning and transfer orders and local Red Cross service record; do not infer pay or an exact chapter.",("jayne-news","jayne-afio")),
    (37,351,"271e8795-1826-5264-b04d-1e0067e2747a","Nancy A. House; Nancy House; Nancy Adama House; OSS wartime employment",A1,ID,
     "This row gives just A.; the separate Nancy Adama M. row is not an exact expansion. No source bridges the names, jobs, rank, or date.",
     "Compare both original folder labels and signatures; seek a dated employment or assignment record for each.",()),
    (38,351,"8cbe9f46-3422-5e3e-b92c-b083bb538cac","Nancy Adama M. House; Nancy Adama House; Nancy A. House; wartime directories",A1,ID,
     "The PDF displays Adama as part of the given-name cell and M. separately. No independent source supports correction to Adams or linkage to Nancy A. House.",
     "Read the original filing and the adjacent Nancy A. House file before searching expanded spelling variants.",()),
    (40,351,"0dfcf649-d2f0-5b0a-bb50-522ec2bce398","Jamie Houser; Jamie and James Houser; WWII employment and OSS",U,ARC,
     "The indexed given name is Jamie. James-name service results and much later Jamie mentions do not establish identity or civilian employment.",
     "Find a signed full name or alias in the folder; do not substitute James without evidence.",()),
    (42,351,"8e2a3b89-393c-586a-a6a3-144943cf06ed","Rose Rogers Houston; Rose R. Houston; OSS and 1940s civilian occupation",U,ARC,
     "The consecutive given-name tokens are visible. No source reviewed establishes whether Rogers is a middle or prior surname, or gives a matching dated job.",
     "Look for a signed full name and personnel appointment before searching with Rogers as a surname.",()),
    (43,351,"4026aef3-9d43-5f7a-9109-4f99ca18f392","Ruby B. Houston; Ruby Houston; OSS and wartime employment",A1,ID,
     "Same-name index-only leads do not give an occupational and wartime match. No private address, identifier, or unrelated modern details are carried into research records.",
     "Find maiden or full middle name and a dated appointment in the original file before using directories.",()),
    (46,351,"123f3e66-2971-53ee-9b95-d4bb211079ad","Albert G. Hovey-King; Albert Hovey King; paving machinery wartime trade press",A1,ID,
     "A 1944 trade report describes a paving equipment executive without a middle initial or OSS link. The timber-drag patent instead prints K. The sources do not establish that either belongs to the index's Albert G.",
     "Verify the protected field and middle initial in the original folder before checking the trade-paper company lead.",("hovey-trade","hovey-patent")),
)


def build():
    index, army, *_ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 350–351",
                    locator="Printed p. 217; original name and grade columns visually checked; protected values withheld"),
               dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; no candidate for the noted exact comparators")]
    materials = (
        ("ann","https://www.washingtonpost.com/archive/local/2002/08/15/obituaries/0ede517e-90a6-4593-884b-852ecc512040/",
         "Obituaries: Ann Battie Horvitz","The Washington Post","The Washington Post","2002-08-15","Ann Battie Horvitz entry; Vassar and OSS, no dates for the earlier institution",C),
        ("horzempa","https://www.legacy.com/us/obituaries/mycentraljersey/name/walter-horzempa-obituary?id=20434270",
         "Walter Horzempa obituary","MyCentralJersey","Legacy.com",None,"Candidate only; check the original file for full identity",C),
        ("trail","https://legal.un.org/riaa/cases/vol_III/1905-1982.pdf","Trail Smelter case: United States of America and Canada",
         "Trail Smelter Arbitral Tribunal","United Nations Reports of International Arbitral Awards","1941-03-11",
         "Vol. III, introductory p. 1905 and second award opening; named chair jointly appointed by the parties",A),
        ("wright","https://www.lib.uchicago.edu/ead/rlg/ICU.SPCL.WRIGHTQ.pdf","Guide to the Quincy Wright Papers",
         "University of Chicago Library","University of Chicago Library",None,"Correspondence file Hostie, Jan, 1940; finding-aid reference only",B),
        ("iwo","https://www.american.edu/library/archives/finding_aids/iwo_fa.cfm","Records of the Institute on World Organization",
         "American University Library","American University Library",None,"Historical note; board participation and 1949 incorporation, not a pre-OSS employer",B),
        ("ny-roster","https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-h",
         "27th Infantry Division World War Two Men Federalized in 1940: H","New York State Military Museum","New York State Military Museum and Veterans Research Center",None,
         "Hotaling surname comparisons; no relationship asserted",A),
        ("hotaling-army","https://cgsc.contentdm.oclc.org/digital/api/collection/p15040coll5/id/2560/download",
         "Military Police Journal, Army Command and General Staff College collection","U.S. Army Military Police",
         "Combined Arms Research Library",None,"Later lieutenant-colonel mention; not evidence of a pre-OSS role",A),
        ("houchins-ge","https://ethw.org/Archives%3ASources_in_Electrical_History_2%3A_Oral_History_Collections_in_U.S._Repositories",
         "Archives: Sources in Electrical History 2: Oral History Collections in U.S. Repositories","IEEE History Center",
         "Engineering and Technology History Wiki",None,"Edward Houchins interview synopsis; candidate only",B),
        ("houchins-navy","https://www.interment.net/united-states/california/riverside-county/riverside/riverside-national-cemetery/transcription/20.php?page=1742&sort=za",
         "Riverside National Cemetery burial records transcription","Interment.net","Interment.net",None,"Same-initial military lead; not tied to the OSS file","D_correlative_or_secondary"),
        ("houck-pa","https://www.phmc.state.pa.us/bah/dam/rg/di/r11_090_DeathIndexes/Death_1942/D-42%20H-J.pdf",
         "Pennsylvania death index, 1942, H–J","Pennsylvania State Archives","Pennsylvania Historical & Museum Commission","1942",
         "Lester C. Houck comparison only; no identity or employment assignment",A),
        ("houff-author","https://www.collectionscanada.gc.ca/obj/thesescanada/vol2/OWTU/TC-OWTU-5422.pdf","Primary Blast Injury of the Head",
         "University of Waterloo thesis","Library and Archives Canada",None,"Bibliography references Charles W. Houff’s infantry history; not a wartime placement",B),
        ("hought-alumni","https://dai.mun.ca/pdfs/hs_fisher/ADSF4102.pdf","Alumni News, July 1943","Alumni News","Memorial University of Newfoundland Digital Archives Initiative",
         "1943-07","Mentions Margaret Houghteling without tie to the index; comparison only",C),
        ("gazette","https://www.thegazette.co.uk/London/issue/36940/supplement/920/data.pdf","Supplement to the London Gazette, 16 February 1945",
         "The London Gazette","The Gazette","1945-02-16","Other Houldsworth name comparisons; none assigned to the indexed person",A),
        ("houlihan-ny","https://museum.dmna.ny.gov/soldiers-and-sailors/service-records/20060160-dmna-medal-card-collection/H",
         "Service Records: DMNA Medal Card Collection, H","New York State Military Museum","New York State Military Museum and Veterans Research Center",
         None,"Houlihan cluster, no matching middle initial or documented link",A),
        ("jayne-news","https://www.clinton-county.org/Archive/ViewFile/Item/3032","Clinton County Republican-News, May 28, 1942",
         "Clinton County Republican-News","Clinton County Archives","1942-05-28",
         "Physical PDF p. 19, photograph caption; Red Cross activities before volunteering for WAAC",C),
        ("jayne-afio","https://www.scribd.com/document/1046506578/McIntosh-Elizabeth-Role-of-Women-in-Intelligence-AFIO-Monograph-5",
         "The Role of Women in Intelligence","Elizabeth P. McIntosh","Association of Former Intelligence Officers",None,
         "AFIO Monograph Series no. 5, OSS commendation list; Jayne House, first lieutenant, WAC",B),
        ("hovey-trade","https://www.worldradiohistory.com/Archive-Heinl-Letter/40s/HEINL-REPORT-1944-10.pdf",
         "Heinl Report, October 1944","Heinl Report","World Radio History","1944-10","October 4 report; paving executive without middle initial, candidate only",C),
        ("hovey-patent","https://patents.google.com/patent/US2518322A/en","Timber drag: U.S. patent 2,518,322",
         "U.S. Patent Office","Google Patents","1950","Inventor rendered Albert K. Hovey-King; conflicting middle initial, not treated as earlier employment",A),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)
    people, attempts, claims, affiliations = [], [], [], []
    for row,box,pid,query,ident,status,note,follow,refs in REVIEWS:
        action = f"Review Box {box}. {follow}"
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=note,research_status=status,
                           manual_review_required=pid!=JAYNE,next_action=action,archival_review_priority="medium" if pid==JAYNE else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 217/{row}: {query}.",query_variant_type="page217_exact_and_variant_context",
                             attempt_number=1,started_at=DATE+"T01:40:00-05:00",completed_at=DATE+"T01:54:00-05:00",
                             outcome="source_reviewed",sources_reviewed=1+len(refs),research_notes=note,next_action=action,
                             research_agent_version=VERSION))

    orgs = [dict(key=P+"red-cross",organization_id="08dc57ba-b5cb-549c-99cd-5e0ced0edb1e",
                 canonical_name="American Red Cross",historical_name="American Red Cross",aliases=["American National Red Cross","Red Cross"],
                 organization_type="humanitarian nonprofit",sector="labor_nonprofit_and_religion",city="Washington",
                 state_or_region="District of Columbia",country="United States",
                 normalization_notes="The historical name is preserved. A documented role does not establish whether the relationship was paid employment or volunteer service."),
            dict(key=P+"tribunal",canonical_name="Trail Smelter Arbitral Tribunal",historical_name="Trail Smelter Arbitral Tribunal",
                 organization_type="binational arbitration tribunal",sector="federal_government",
                 normalization_notes="Established under the U.S.–Canada convention; the jurist's role does not imply employment by either government.")]
    for key,pid,organization,as_found,role,ident,pub,confidence,quality,day,claim,note,refs in (
        ("jayne-red-cross",JAYNE,"red-cross","Red Cross","Wartime Red Cross participant",H,"published","high",C,None,
         "The May 28, 1942 account places Jayne House in Red Cross activities before her volunteering for the Women’s Army Auxiliary Corps.",
         "The photograph caption explicitly gives the sequence. It does not identify her duties, pay, length of service, chapter, or date of entry into OSS.",
         (("jayne-news","supports"),("jayne-afio","context_only"))),
        ("hostie-tribunal",HOSTIE,"tribunal","Trail Smelter Tribunal","Arbitration tribunal chair",P1,"publish_qualified","medium",A,"1941-03-11",
         "A Belgian jurist named Jan Frans Hostie chaired the Trail Smelter tribunal; the identification with the indexed Jan Hostie is provisional.",
         "The second award names Jan Frans Hostie and dates the tribunal's work to March 1941. The precise identity link to the index, terms of service and OSS chronology are unresolved.",
         (("trail","supports"),("wright","context_only"),("iwo","context_only"))),
    ):
        identity = JAYNE_MATCH if pid==JAYNE else HOSTIE_MATCH
        affiliations.append(dict(key=P+key,person_id=pid,organization_key=P+organization,organization_name_as_found=as_found,
                                 relationship_type="professional_affiliation",role_title=role,end_date=day,
                                 date_precision="Dated final award only" if day else "Documented before May 28, 1942 account; no tenure dates",
                                 pre_oss_temporal_basis="documented_prewar",identity_confidence=ident,claim_confidence=confidence,
                                 source_quality=quality,publication_status=pub,research_notes=note))
        claims.append(dict(key=P+key+"-claim",person_id=pid,affiliation_key=P+key,claim_type="other_pre_oss_affiliation",
                           claim_text=claim,evidence_paraphrase=note,identity_match_assessment=identity,temporal_assessment=note,
                           publication_status=pub,claim_confidence=confidence,source_quality=quality,match_notes=identity,
                           sources=[dict(source_key=P+k,support_type=s) for k,s in refs]+[dict(source_key=P+"index",support_type="context_only")]))
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,organizations=orgs,person_updates=people,
                research_attempts=attempts,affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
