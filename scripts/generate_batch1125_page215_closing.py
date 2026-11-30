"""Save page 215 documentary evidence and unresolved first reviews."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1125-p215-closing-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page215-closing_batch-1125_2026-11-30.json"
CARL = "fad1c4e2-4a31-520c-9839-cf7a62dfdad4"
HOOKER = "33276eae-411a-532e-895c-89eda96a3c86"
EDGAR = "e8f99fa9-7024-50a6-9eac-8d34cce12a1d"
HOPIAK = "73a9c853-8472-5d4a-8087-aadfc9b750cc"
TRANSCRIPT = "https://www.irwincollier.com/harvard-economics-ph-d-alumnus-edgar-m-hoover-1932/"

ROWS = """1|346|507503ed-8222-5e62-8264-d6daafa1e2ea|Robert P. Honsaker / Robert P. Hunsaker, T/5|ambiguous|Printed Honsaker and the technical grade are clear. Other-initial Hunsaker enlistments and bare-surname wartime hits do not supply a matching identity or employer.|-|Confirm signed spelling and protected field against early Army orders.
2|346|0b557932-af84-5230-aedd-a6f3086a7544|Earl A. Hood / Earl Hood|ambiguous|Discovery returned an Earl M. Hood with a different middle initial and an Earl Hood Jr. associated with a later war. Neither establishes this filing's prior work.|-|Use the jacket to establish the middle name, date, and place before matching directories.
3|346|1fd7bfad-5164-5179-a3aa-bbfe760c0675|Irene R. Hood / Irene Hood|unresolved|Index and variant discovery did not yield a documented workplace with a second identifier. A namesake with Irene as a middle name is not enough.|-|Establish full name, wartime location, and appointment first.
5|346|a6908f78-945d-51fb-8254-66aa3b56fd82|William J. Hood / William Hood, T/Sgt|ambiguous|Similar military names and the surname alone did not connect any earlier civilian employment to the indexed technical sergeant.|-|Confirm full name and first branch or unit, then compare enlistment and directories.
7|346|d613e657-83d3-5796-aac7-daaf023c3d45|Frances W. Hook / Frances Hook|unresolved|Searches surfaced a historical namesake from another war and later unrelated records, not a corroborated 1940s job or posting.|-|Find an independent middle name and wartime locality in the original file.
8|346|530d5197-f249-5e90-a310-8e04914ca518|Maj. John F. Hook / John Hook|unresolved|Wartime rank and name searches did not isolate a dated employer or independently connected major. Do not infer a branch from rank alone.|-|Verify the commission and posting history against signed official orders.
11|346|2bacbdf6-0638-567e-acc0-4ae679c267e8|Maj. Walter E. Hook / Walter Hook|ambiguous|Burial-index hits with other middle letters and unrelated contemporary names did not corroborate the indexed major or earlier work.|-|Look for commissioning or transfer orders with an additional identifier.
12|346|4e2fe475-0007-57af-8a1c-a99dae795a3b|Maj. Hebert M. Hooker / Herbert M. Hooker|ambiguous|The printed entry is Hebert with the major grade. The adjacent Herbert line has no grade. The added letter is a search variant only; no direct duplication evidence was found.|-|Compare both Box 346 jackets, signatures and any source cross-reference before merging.
13|346|e4ef4791-df57-5d58-9ad9-aab1efbf47ec|Herbert M. Hooker / Hebert M. Hooker|ambiguous|The adjacent Hebert filing differs in the given name and rank field. No independent wartime source warrants transferring the grade, earlier work or identity.|-|Check for two jackets versus a corrected original entry and independently confirm service.
14|346|0837671f-eb04-5d37-b338-b24a909bafdd|Marion Hooker / M. Hooker|unresolved|Available period references do not connect any exact-name candidate to the unnumbered OSS entry or a dated prior employer.|-|Find a dated locality or middle name before using local directories.
17|346|5fadf312-1a7c-54c9-8cc5-a794a4c6f3c1|Dorris V. Hooper / Doris V. Hooper / Dorris Hooper|ambiguous|Similar Doris and Dorris entries have other middle letters or no relationship to OSS. No employer or alternate spelling can be adopted on present evidence.|-|Check spelling and second identifier from the original jacket.
18|346|14a917c6-cb68-503c-bed8-521ba6d7456a|T/Sgt Paige B. Hooper / Paige Hooper / Page B. Hooper|unresolved|Modern namesakes and different-name military results do not connect to the technical sergeant entry.|-|Verify the given name, branch, and original assignment documents.
19|346|d523c25b-e16f-5349-bb3e-de795949717e|Robert F. Hooper / Robert Hooper|unresolved|An exact full name with usable wartime corroboration and a dated earlier role was not isolated.|-|Start from the original posting or locality and test Army and civilian candidates anew.
22|348|cb5b3103-e290-5405-ad98-1c40b79ce030|Louise M. Hoopy / Louise Hoopy / Louise M. Hoopes|unresolved|The unusual surname is clearly printed. Alternate surnames and keyword coincidences returned no corroborating pre-OSS evidence.|-|Review separately listed Box 348 for an original signature and employment chronology.
23|347|5b94d12f-7b81-5e02-bc24-ff0e7ceacb4a|Frank J. Hoose / Frank Hoose|ambiguous|The plausible military lead uses Frank G., not the indexed J. Other Hoose results do not show the correct full name and service.|-|Establish middle name and military or civil-service linkage before accepting an employer.
24|347|96f66964-5990-5202-94a4-355f431e7133|John W. Hoot / John Hoot / J. W. Hoot|ambiguous|The 1943 Rochester alumni bulletin's naval officer is William H. Hoot, not John W. Similar directory matches did not provide a bridge.|rochester|Confirm the full name and branch before further unit or employer searches.
27|347|75dc12e2-fa6b-5207-947f-9e7d785a156e|John L. Hoover / John Hoover|unresolved|Same-surname material and John Edgar Hoover results do not identify this separate John L. filing or an earlier occupation.|-|Use the original middle name and locality, and keep distinct from John E. and Edgar M.
30|347|1d0621c4-6548-5874-bf9a-e5be5c46c9d4|Robert E. Hoover / Robert Hoover, printed line 30|ambiguous|Two Robert E. Hoover entries share the displayed name and box. Broad wartime name results lack an independent link to this specific line.|-|Compare the two jackets and retain both source rows regardless of the identity decision.
31|347|586ef2c4-43c9-5da3-a77b-d97473c7ffab|Robert E. Hoover / R. E. Hoover, printed line 31|ambiguous|The same-name adjacent filing is still separate. Historical results do not tell which filing belongs to any namesake or establish a common employer.|-|Look for an original cross-reference or independent service evidence before joining.
32|347|bfda3d78-8cbf-5d5e-b57e-c2c096982f73|Chester R. Hope / Chester Hope|unresolved|Wartime and earlier-occupation discovery did not return a dated source tying a workplace to the exact indexed identity.|-|Retrieve full name, locality, and earliest posting for disambiguation.
33|347|bcc31a7e-07ea-543d-aba1-0c79ad2f37b8|Dorothy W. Hope / Dorothy Hope|unresolved|Full and shortened name checks did not isolate a reliable wartime appointment or an occupation corroborated for the indexed person.|-|Confirm initial and locality before using directories or an obituary.
34|347|b8fdde50-68f3-55b1-a0b3-c2dbadc3ebca|Lillie J. Hope / Lillie Hope|unresolved|Search results included other war participants and OCR coincidences, but no dated occupation tied to this name and filing.|-|Check original spelling, military or civilian status, and birthplace or place of work.
36|347|f7fe1393-2ba5-58ca-bf41-121647fe7057|Anne A. Hopkins / Anne Hopkins|unresolved|The exact displayed name appears in modern data but not with WWII identifiers or an accessible pre-OSS appointment record.|-|Identify the middle name and wartime workplace locality from the archival file.
37|347|6eb66eb1-5192-5551-9cca-9b3612808207|1st Lt. Arthur H. Hopkins / Arthur Hopkins|ambiguous|Other middle initials and different-rank military entries did not corroborate this lieutenant's branch or earlier assignment.|-|Check the first set of orders for branch, commissioning date and unit.
38|347|7a70174c-14d0-5506-97b8-7175220540a7|Charles M. Hopkins / Charles Hopkins|unresolved|Military and directory discovery did not connect a dated job to the exact identity in this unranked filing.|-|Retrieve an independent date, full name or locality before assigning roles.
40|347|cfc1008a-d9b4-5c07-bdb5-891e7d875de0|Mary P. Hopkins / Mary Hopkins|unresolved|Same-name obituary and government discovery did not produce a wartime bridge. Nothing from the other Hopkins filings is transferred.|-|Confirm full name and location from this original jacket.
41|347|03da4d39-5b76-5fd3-91b5-fc5bfc856824|Minnie W. Hopkins / Minnie Hopkins|unresolved|Memorial index leads name a possible same-name person but do not establish OSS or a dated employer.|-|Seek a contemporary record with a second identifier and prior work.
44|347|f9a26aef-92a1-59f8-aa2f-897842077e4f|Capt. Veron G. Hopper / Vernon G. Hoppers / Vernon G. Hopper|ambiguous|The printed captain is Veron G. Hopper. The other filing adds an n to the given name and an s to the surname and leaves rank blank. No matching order justifies a merge.|-|Compare both signed jackets and the captain's commissioning and transfer orders.
45|347|b9e4be4b-e1a4-5f0a-a8df-9f87719b2917|Wesley Hopper / W. Hopper|unresolved|OCR co-occurrences of OSS with an unrelated later Wesley Hopper did not establish identity or a prior role.|-|Obtain a wartime locality and any additional initial before namesake research.
46|347|a477d9a4-7520-55f5-9245-52a53575a14c|Vernon G. Hoppers / Veron G. Hopper / Vernon G. Hopper|ambiguous|The printed Vernon G. Hoppers filing has no grade. No source independently ties it to the separately printed captain or a named employer.|-|Preserve exact spelling while comparing both Box 347 jackets and signed orders."""

EDGAR_ID = ("The 1947 Michigan Alumnus names Edgar M. Hoover as an economics faculty member and identifies his OSS "
            "service. The March 1966 University of Pittsburgh release independently identifies the Michigan faculty "
            "member as an OSS economist. These accounts and the full indexed name support the connection; "
            "he is not assigned the John E., John L. or Reeve Hoover records.")
EDGAR_NEXT = ("Read the personnel jacket and appointment orders for the exact dates, sequence of wartime agency postings, "
              "and any gap between the fuel-rationing branch and OSS.")
MATERIALS = (
    ("umich",TRANSCRIPT,"The Michigan Alumnus: Member of Council of Economic Advisers",
     "Alumni Association of the University of Michigan","The Michigan Alumnus; transcription by Irwin Collier",
     "1947","p. 427, headed resignation from Michigan; direct archive link unavailable in this review",B),
    ("pitt",TRANSCRIPT,"University of Pittsburgh press release, March 28, 1966: Edgar M. Hoover",
     "University of Pittsburgh","University of Pittsburgh; transcription by Irwin Collier",
     "1966-03-28","pitt:pittpressreleases19660077; promotion notice and OSS economist identification",B),
    ("harvard",TRANSCRIPT,"Report of the President of Harvard College, 1935–1936",
     "Harvard University","Harvard University; course-list transcription by Irwin Collier",
     "1936","p. 84, Economics 56; Harvard DRS 427018336",A),
    ("nps","https://www.nps.gov/articles/oss-in-action-the-pacific-and-the-far-east.htm",
     "OSS in Action: The Pacific and the Far East","John Whiteclay Chambers II","National Park Service",
     None,"Detachment 404 and Arakan Field Unit; John C. Hooker Jr.; nn. 87–88 citing his 1944 account",B),
    ("sacquety","https://oaktrust.library.tamu.edu/server/api/core/bitstreams/b13e7264-3688-47ef-84eb-6cd0f833fb92/content",
     "The Organizational Evolution of OSS Detachment 101 in Burma, 1942–1945","Troy James Sacquety",
     "Texas A&M University", "2008-05","Printed p. 150, nn. 355 and 357, Carl Hook to L. W. Lowman report locator",C),
    ("ocs","https://artilleryocshistory.org/uploads/1/4/5/9/145902858/ocs_class_rosters_1940s__updated_7-21-2025_.pdf",
     "1940s Field Artillery Officer Candidate School class rosters",None,"Field Artillery OCS history project",
     "2025-07-21","Class 90-43, August 13–December 9, 1943; right column, George A. Hopiak",B),
    ("canal","https://ufdcimages.uflib.ufl.edu/UF/00/09/73/66/00152/UF00097366_00152.pdf","The Panama Canal Review",
     "Panama Canal Company","University of Florida Digital Collections","1956-09-07",
     "p. 15, personnel list; boatbuilder is Anthony H. Hopiak, not George A.",A),
    ("rochester","https://www.lib.rochester.edu/IN/RBSCP/Databases/Attachments/Reviews/1943/22-2/1943_December.pdf",
     "University of Rochester alumni review, December 1943",None,"University of Rochester Libraries","1943-12",
     "Wartime alumni roll, William H. Hoot; different name from John W. Hoot",B),
)


def build():
    index, army, *_ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 346–348",
             locator="Printed p. 215, original names; protected fields withheld"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; protected comparison context only"),
    ]
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in MATERIALS)
    people, attempts, claims = [], [], []

    def review(row, box, pid, name, identity, note, extras, step, status=None, variants=None, candidate=False):
        action = f"Review Box {box}. {step}"
        status = status or ("requires_archival_review" if identity=="unresolved" else "needs_identity_review")
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           manual_review_required=True,next_action=action,
                           archival_review_priority="medium" if identity in ("unresolved","high_confidence") else "high",
                           **({"name_variants":variants} if variants else {})))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 215/{row}, Box {box}, {name}; exact or variant OSS, wartime and occupation '
                             f'discovery; additional evidence reviewed: {", ".join(extras) if extras else "none"}.',
                             query_variant_type="page215_exact_variant_and_archival_referral",attempt_number=1,
                             started_at=DATE+"T00:53:53-05:00",completed_at=DATE+"T01:01:30-05:00",
                             outcome="candidate_found" if candidate else "source_reviewed",
                             sources_reviewed=1+len(extras),research_notes=note,next_action=action,
                             research_agent_version=VERSION))

    for line in ROWS.splitlines():
        row,box,pid,name,identity,note,refs,step = line.split("|")
        review(row,box,pid,name,identity,note,tuple(refs.split()) if refs!="-" else (),step)

    review(6,346,CARL,"1st Lt. Carl Hook / Carl Hook communications / Carl Hook Lowman","probable",
           "A Texas A&M dissertation cites a Carl Hook communication report in OSS Detachment 101 context. "
           "The citation alone does not give rank, independent identity details or a predecessor assignment.",
           ("sacquety",),"Inspect the original August communications report and the Box 346 file.",candidate=True)
    hooker_id = ("The NPS history, citing his own 1944 account, identifies OSS Lieutenant John C. Hooker Jr. "
                 "with the same given name, middle initial, suffix and rank as the Hoooker line. This supports the "
                 "otherwise strongly matching variant while preserving the printed three-o spelling.")
    hooker_time = ("The account establishes OSS training in 1944 but not the prior Army unit, civilian job, or first "
                   "appointment date. An OSS training assignment is not a pre-OSS role.")
    review(15,346,HOOKER,"Lt. John C. Hoooker Jr. / John C. Hooker Jr.","high_confidence",
           hooker_id+" "+hooker_time,("nps",),"Locate the original 1944 autobiographical manuscript or Army entry orders.",
           status="requires_archival_review",variants=["John C. Hooker Jr."])
    review(26,347,EDGAR,"Edgar M. Hoover / Edgar Malone Hoover Jr.","high_confidence",
           EDGAR_ID,("umich","pitt","harvard"),EDGAR_NEXT,status="documented_prewar_employer_found",
           variants=["Edgar Malone Hoover Jr."])
    review(35,347,HOPIAK,"George A. Hopiak / George Hopiak","probable",
           "The 90-43 Field Artillery officer candidate roster gives the distinctive full name. No service linkage or "
           "OSS entry date can be established from the roster alone. A Panama Canal boatbuilder entry is for Anthony H.",
           ("ocs","canal"),"Check class commissioning orders against the original OSS filing and date of appointment.",candidate=True)

    def refs(*keys):
        return [dict(source_key=P+k,support_type="supports" if support else "context_only") for k,support in keys]

    claims.append(dict(key=P+"hooker-identity",person_id=HOOKER,claim_type="identity",
                       claim_text="The National Park Service identifies the OSS lieutenant as John C. Hooker Jr.",
                       evidence_paraphrase=hooker_time,identity_match_assessment=hooker_id,temporal_assessment=hooker_time,
                       match_notes=hooker_id,source_quality=B,claim_confidence="high",publication_status="published",
                       sources=refs(("nps",True),("index",False))))

    orgs = []
    for key, oid, name, kind, sector, city, region, aliases, active, notes in (
        ("harvard-org","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University","university","academia_and_research",
         "Cambridge","Massachusetts",[],None,None),
        ("michigan","4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a","University of Michigan","university","academia_and_research",
         "Ann Arbor","Michigan",["U-M","Michigan"],None,"Existing heavily linked canonical organization reused."),
        ("nrpb","07de266e-8648-58cc-aa30-7494c2ce9439","National Resources Planning Board","federal planning agency","federal_government",
         "Washington","District of Columbia",[],None,None),
        ("opa","22df26e9-7191-58a7-a228-6a6cc8dfa4f1","Office of Price Administration","federal wartime agency","federal_government",
         "Washington","District of Columbia",["OPA"],"1941-1947",
         "Existing canonical organization reused. Government service is not converted into private employment."),
    ):
        orgs.append(dict(key=P+key,organization_id=oid,canonical_name=name,historical_name=name,organization_type=kind,
                         sector=sector,city=city,state_or_region=region,country="United States",aliases=aliases,
                         active_dates=active,normalization_notes=notes))

    affiliations = []
    for key,org,role,relation,start,end,precision,timing,support in (
        ("harvard-org","Harvard University","Economics instructor","employment","1935","1936",
         "The 1935–36 teaching observation, not complete tenure",
         "The annual report's course entry and the Michigan account document earlier Harvard teaching. "
         "The course-year dates are not hiring and departure dates.",("umich","harvard")),
        ("michigan","University of Michigan","Economics faculty member","employment","1936",None,
         "Faculty start year; intervening wartime leave",
         "The Michigan account dates faculty membership to 1936 and describes wartime leave. "
         "It does not make his academic appointment the immediate OSS predecessor.",("umich",)),
        ("nrpb","National Resources Planning Board","Wartime government service","government_assignment",None,None,
         "Distinguished by narrative sequence; exact months unstated",
         "Michigan Alumnus documents the planning-board role during wartime leave before the later OSS service. "
         "It does not date the individual appointments or give a title.",("umich",)),
        ("opa","Office of Price Administration","Fuel-rationing branch staff","government_assignment",None,None,
         "Relative sequence only; exact months unstated",
         "Michigan Alumnus places fuel-rationing work before OSS service. It does not give dates or rule out "
         "an intervening assignment; no immediate-predecessor claim is made.",("umich",)),
    ):
        full = P+key+"-role"
        affiliations.append(dict(key=full,person_id=EDGAR,organization_key=P+key,organization_name_as_found=org,
                                 role_title=role,relationship_type=relation,start_date=start,end_date=end,
                                 date_precision=precision,pre_oss_temporal_basis="documented_prewar",
                                 identity_confidence="high_confidence",claim_confidence="high",source_quality=B,
                                 publication_status="published",research_notes=timing,
                                 **({"employer_name_status":"named"} if relation=="employment" else {})))
        claims.append(dict(key=full+"-claim",person_id=EDGAR,affiliation_key=full,claim_type="other_pre_oss_affiliation",
                           claim_text=f"{role} — {org}.",evidence_paraphrase=timing,identity_match_assessment=EDGAR_ID,
                           temporal_assessment=timing,match_notes=EDGAR_ID,source_quality=B,claim_confidence="high",
                           publication_status="published",sources=refs(*[(k,True) for k in support],("pitt",False),("index",False))))

    return dict(bundle_version=VERSION,reviewer="Before OSS page 215 closing reviewer",sources=sources,
                organizations=orgs,person_updates=people,research_attempts=attempts,affiliations=affiliations,claims=claims)


if __name__=="__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
