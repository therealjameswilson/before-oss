"""Build the replayable Army and career reviews for NARA index page 208."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

P = "b1118-p208-army-careers-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page208-army-careers_batch-1118_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1118_page208_army_careers.csv"
HILTY = "f7102672-aadf-5bb5-b277-c5e074b45904"
MARTIN = "c3b2ac1c-b064-51ac-949f-f14ebc14c9af"
MARTTIN = "8c54ce04-83c7-593c-962e-a11dea32fd89"
KALO = "8d3db0ef-4b0a-59e1-8a21-89b5b439f323"
DUP = "p208-martin-marttin-himler-b335"

# Name, protected comparison (UUID only), dated observation, and printed classification.
ROWS = """11|d25a118e-8ef6-5a28-ac0a-3ec6bec0faf2|Richard F. Hill|f1c24f79-646d-594b-8f5d-276c0d90dc36|1942-09-03|992||
13|03cc1022-6b08-5177-be4c-874aa44b77b1|Stanton A. Hill|72189e52-b766-57db-b5b0-dda733698026|1943-07-15|180|171, 1-80|Salesperson selling to consumers
14|95de9f50-279d-5bdd-a588-21ee5f823207|Walter S. Hill|9fbe4210-4090-56c5-a548-d3ce72435b23|1942-05-04|525|174, 5-25|Carpenter
21|c8826502-9137-5878-9d92-8210a36a33e7|George Hillias|53d1512e-3540-5a45-abee-53473ef48f05|1943-01-23|138|171, 1-38; 304|Stock clerk
30|64cf8d6b-f9f0-54b2-990a-60a82ba21134|Francis H. Hilton|ec97a783-3fce-5979-87ee-b33ddcfc2d13|1942-11-27|583|175, 5,7,9-83; 173, skill key|Skilled mechanic or repairer, not elsewhere classified
37|0e9e9ab6-952e-5c8d-a4a2-64abf1b17903|Lawrence H. Hince|08a4bf6e-2490-5960-b8c2-5d03e06c73b7|1942-11-06|794|175, 7-94|Machinist’s apprentice
40|6cf13899-d05d-516b-a251-bb913c95275a|Joseph C. Hindman|b861aca5-0049-5c5f-8135-32654e7b3549|1946-05-07|345||
45|8347742f-669f-574f-95f8-c748ffbf8cf9|Arthur S. Hines|92084428-0ebf-5f6d-a0cc-0aa9921c5ed6|1942-11-17|105||"""

HOLD = {
    11: "Code 992 is not interpreted as student status: the classification instructions verified for that meaning are later than this entry.",
    40: "This Army entry is dated May 1946, after OSS was dissolved. Its civilian field is not evidence of a pre-OSS occupation.",
    45: "The protected field agrees, but the Army name is printed as HIN S ARTHUR S. No independent record bridges the damaged surname. The occupational category is not assigned.",
}
HILLIAS_ID = ("The nonshared protected field and forename agree; Army gives HILLIA without the final S. "
              "The Group VII roster and battalion memorial independently attest the distinctive indexed name in wartime Army service.")
HILTY_ID = ("Restoring one leading zero to the shorter indexed field gives the nonshared official Army comparison. "
            "The Army name and middle initial agree with the indexed staff sergeant.")
HIMLER_ID = ("The press and the published memoir agree on Martin Himler, the newspaper editor and OSS officer. "
             "The first Box 335 filing has the exact given-name spelling but supplies an uncorroborated A; "
             "the second reads Marttin M. The two filings are preserved without assigning the biography to both.")
KALO_ID = ("The White House appointment biography supplies the exact distinctive full indexed name, and the Senate "
           "biography identifies both the veterinary degree and service with OSS.")

MATERIALS = (
    ("greek-roster", "https://www.anamniseis.net/dodekanisioi-sto-elliniko-tagma-tis-amerikis-kai-sto-office-of-strategic-services/",
     "Dodecanesians in the Greek Battalion of America and the Office of Strategic Services", "Manolis Kassotis", "Anamniseis", "2023-05-22",
     "Group VII roster dated May 16, 1944; rank and exact spelling only", C),
    ("greek-memorial", "https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=1",
     "Company C, 2671st Special Reconnaissance Battalion memorial", None, "American War Memorials Overseas", None,
     "English inscription and battalion roster, monument 1865", C),
    ("himler-nps", "https://npgallery.nps.gov/NRHP/GetAsset/NRHP/91001667_text", "Martin Himler House: National Register nomination",
     "National Register nomination preparers", "National Park Service", "1991", "NRHP 91001667, section 8, pp. 1–3", B),
    ("himler-journal", "https://misc.bibl.u-szeged.hu/75708/1/hu_b1_mhd_1183_1941_03_06.pdf", "Magyar Bányászlap, March 6, 1941",
     "Associated Hungarian Weeklies of America", "University of Szeged, Klebelsberg Library", "1941-03-06", "Printed p. 4, masthead; editor and publisher lines", C),
    ("himler-morehead", "https://scholarworks.moreheadstate.edu/magyar_banyaszlap/", "Hungarian Miners’ Journal (Magyar Banyaszlap) Archives",
     None, "Morehead State University", None, "Collection introduction and indexed issues; early editor and publisher", B),
    ("himler-book", "https://www.jstor.org/stable/jj.28697773", "The Making of an American: The Autobiography of a Hungarian Immigrant, Appalachian Entrepreneur, and OSS Officer",
     "Martin Himler; edited by Cathy Cassady Corbin", "University of Tennessee Press", "2018",
     "Book description and publication record; does not corroborate either index middle initial", B),
    ("hineman-senate", "https://www.govinfo.gov/content/pkg/GPO-CRECB-1986-pt12/pdf/GPO-CRECB-1986-pt12-7-1.pdf",
     "Congressional Record, Senate, July 24, 1986", "United States Senate", "Government Publishing Office", "1986-07-24",
     "Printed p. 17556, Background to the nomination of Kalo A. Hineman; dates of the service assignments not given", A),
    ("hineman-nomination", "https://www.reaganlibrary.gov/archives/speech/appointments-nominations-may-22-1986",
     "Appointments and nominations, May 22, 1986", "Office of the White House Press Secretary", "Ronald Reagan Presidential Library", "1986-05-22",
     "Nomination of Kalo A. Hineman, biographical paragraphs; professional degree and postwar work dates", A),
    ("ksu-history", "https://www.k-state.edu/provost/policies-resources/university-handbook/fhseca.html",
     "University Handbook, Section A: Introduction", "Kansas State University", "Kansas State University", None,
     "A2, institutional name in use from 1931 until 1959", B),
)


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s,k in zip(official(), ("index","army","tech","codes"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 334–335", locator="Printed p. 208; protected values not reproduced")
    sources[1]["locator"] = "ASNEF.FIN.DAT; protected page 208 comparisons"
    sources[3]["locator"] = "Physical pp. 171, 173–175 and 304; occupation entries and skill-level key"
    sources.extend(dict(source(P+k,url,title,author,repo,day,loc,quality),access_date=DATE)
                   for k,url,title,author,repo,day,loc,quality in MATERIALS)
    orgs = [
        dict(key=P+"army-org", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4", canonical_name="United States Army",
             historical_name="U.S. Army", sector="military", organization_type="military service", country="United States"),
        dict(key=P+"journal-org", canonical_name="Hungarian Miners’ Journal", historical_name="Magyar Bányászlap",
             aliases=["Magyar Banyaszlap"], sector="journalism_and_media", organization_type="weekly newspaper", country="United States",
             normalization_notes="Publication appeared in multiple cities. Associated Hungarian Weeklies of America was publisher of the cited 1941 issue, not established here as the person's direct payroll employer."),
        dict(key=P+"coal-org", canonical_name="Himler Coal Company", historical_name="Himler Coal Company",
             sector="business_and_industry", organization_type="coal mining cooperative", country="United States",
             normalization_notes="Early operations in West Virginia; moved across the Tug Fork to Kentucky. Coal mining, not an oil company."),
        dict(key=P+"ksu-org", canonical_name="Kansas State University", historical_name="Kansas State College of Agriculture and Applied Science",
             aliases=["Kansas State College"], sector="academia_and_research", organization_type="land-grant college",
             city="Manhattan", state_or_region="Kansas", country="United States",
             normalization_notes="Historical name used in the 1931–1959 period according to the university handbook."),
        dict(key=P+"vet-org", canonical_name="United States Army Veterinary Corps", historical_name="Veterinary Corps",
             sector="military", organization_type="Army corps", country="United States"),
    ]
    people, attempts, claims, affs, decisions = [], [], [], [], []

    def ref(k, locator=None, support="context_only"):
        return dict(source_key=P+k,locator_override=locator,support_type=support)

    def indexed(row):
        return ref("index", f"Printed p. 208/{row}, Box {334 if row <= 25 else 335}")

    def review(row, pid, name, status, who, identity, note, refs, step, rejected=0, **extra):
        next_action = f"Review Box {334 if row <= 25 else 335}. {step}"
        people.append(dict(person_id=pid,identity_status=who,identity_evidence=identity,research_status=status,
                           manual_review_required=True,archival_review_priority="medium" if status == "occupation_only_found" else "high",
                           next_action=next_action,**extra))
        labels = ", ".join(r["source_key"].removeprefix(P) for r in refs)
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 208/{row}: "{name}"; reviewed {labels}.',
                             query_variant_type="page208_occupation_and_pre_oss_career",attempt_number=1,
                             started_at=DATE+"T21:56:00-05:00",completed_at=DATE+"T22:04:00-05:00",
                             outcome="source_reviewed",sources_reviewed=len(refs),candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None,research_notes=note,next_action=next_action,
                             research_agent_version=VERSION))

    def claim(k,pid,kind,statement,note,identity,timing,refs,*,link=None,quality=A,confidence="high",pub="published"):
        claims.append(dict(key=P+k,person_id=pid,claim_type=kind,claim_text=statement,affiliation_key=link,
                           evidence_paraphrase=note,identity_match_assessment=identity,temporal_assessment=timing,
                           source_quality=quality,claim_confidence=confidence,publication_status=pub,match_notes=identity,sources=refs))

    def affiliation(k,pid,org,as_found,title,relation,day,precision,basis,who,identity,statement,timing,refs,q,
                    confidence="high",pub="published",**extra):
        link = P+k
        affs.append(dict(key=link,person_id=pid,organization_key=P+org,organization_name_as_found=as_found,
                         role_title=title,relationship_type=relation,start_date=day,date_precision=precision,
                         pre_oss_temporal_basis=basis,identity_confidence=who,claim_confidence=confidence,
                         publication_status=pub,source_quality=q,research_notes=timing,**extra))
        claim(k+"-claim",pid,"other_pre_oss_affiliation",statement,timing,identity,timing,refs,link=link,
              quality=q,confidence=confidence,pub=pub)

    for item in ROWS.splitlines():
        row,pid,name,cid,day,code,loc,role = item.split("|")
        row = int(row)
        historical = day < "1942-06-13"
        timing = OBSERVATION + (" The entry predates the establishment of OSS." if historical else
                                " The date does not establish the order relative to the first OSS assignment.")
        identity = {21:HILLIAS_ID,37:EXACT+" The Army name includes an additional J; no suffix or spelling correction is inferred.",
                    45:HOLD[45]}.get(row,EXACT)
        refs = [indexed(row),ref("army",f"Protected comparison; entry dated {day}","context_only" if row==45 else "supports"),ref("tech")]
        extra = {}
        if row == 21:
            refs.extend([ref("greek-roster",support="supports"),ref("greek-memorial",support="supports")])
            extra.update(personnel_category="enlisted_army_personnel",commissioned_officer=False)
        if role:
            refs.append(ref("codes",f"Physical p. {loc}; code {code}","supports"))
        note = HOLD.get(row, "The category does not identify an employer, workplace or narrower job title. " + timing)
        status = "occupation_only_found" if role else "needs_identity_review" if row == 45 else "requires_archival_review"
        review(row,pid,name,status,"ambiguous" if row==45 else "high_confidence",identity,note,refs,
               "Verify the original personnel record; identify any preceding assignment and the civilian employer separately.",**extra)
        decisions.append((cid,"plausible" if row==45 else "accepted",identity+(" "+note if row in HOLD and row!=45 else "")))
        if not role:
            claim(f"identity-{row}",pid,"identity","The Army comparison does not establish a civilian occupation before OSS.",note,
                  identity,"No pre-OSS employment or assignment sequence established by this entry.",refs,
                  confidence="medium" if row==45 else "high",pub="publish_qualified")
            continue
        link = P+f"occupation-{row}"
        pub = "published" if historical else "publish_qualified"
        affs.append(dict(key=link,person_id=pid,role_title=role,occupation=role,relationship_type="unknown",start_date=day,end_date=day,
                         date_precision="Dated Army-entry observation only",pre_oss_temporal_basis="documented_prewar" if historical else "temporal_relation_uncertain",
                         identity_confidence="high_confidence",source_quality=A,claim_confidence="high",publication_status=pub,research_notes=note))
        claim(f"occupation-claim-{row}",pid,"occupation",f"The Army entry dated {day} records the civilian category: {role}.",
              note,identity,timing,refs,link=link,pub=pub)

    hrefs = [indexed(34), ref("army","One-zero-padded protected comparison; dated September 19, 1939","supports"),ref("tech")]
    hnote = "The official Army file dates the entry to 1939. Neither his earlier employer nor the last Army unit before OSS is documented here."
    review(34,HILTY,"James R. Hilty","requires_archival_review","high_confidence",HILTY_ID,hnote,hrefs,
           "Confirm the service interval and final Army unit before OSS; check civilian employment separately.",
           personnel_category="enlisted_army_personnel",commissioned_officer=False)
    affiliation("hilty-army",HILTY,"army-org","Army","Army entry; unit unconfirmed","military_assignment","1939-09-19",
                "Single entry date; no end date or rank at entry asserted","documented_prewar","high_confidence",HILTY_ID,
                "An official Army entry for James R. Hilty is dated September 19, 1939, before OSS was established.",hnote,hrefs,A)

    pair = ref("index","Printed p. 208/35–36, Box 335; two separate filings")
    mrefs = [pair,ref("himler-journal",support="supports"),ref("himler-morehead"),
             ref("himler-nps",support="supports"),ref("himler-book",support="supports")]
    mnote = "Archives document newspaper editorship and a coal-company founding well before OSS. The index-file assignment remains provisional; neither partnership, salary, nor the final job before OSS has been established."
    review(35,MARTIN,"Martin A. Himler / Martin Himler / Himler Márton","needs_identity_review","probable",HIMLER_ID,mnote,mrefs,
           "Compare both Himler jackets for a cross-reference and check the newspaper-to-OSS chronology.",possible_duplicate_group=DUP)
    review(36,MARTTIN,"Marttin M. Himler / Martin Himler","needs_identity_review","ambiguous",HIMLER_ID,
           "A different middle initial, doubled t and lack of an independent document for this exact file prevent assigning the journalist's history to this filing.",
           [pair,ref("himler-book")],"Compare both jackets; preserve the printed spelling and both source rows.",possible_duplicate_group=DUP)
    affiliation("himler-editor",MARTIN,"journal-org","Magyar Bányászlap (Hungarian Miners’ Journal)","Founder and editor",
                "professional_affiliation","1941-03-06","Dated masthead observation; editorship began earlier; no termination date asserted",
                "documented_prewar","probable",HIMLER_ID,"A March 1941 masthead lists Martin Himler as editor of the Hungarian Miners’ Journal; the index-file link is provisional.",
                "The masthead identifies the publication and editorship, not a payroll relationship or whether this was his last work before OSS.",
                mrefs,C,confidence="medium",pub="publish_qualified",city="Detroit",state_or_region="Michigan",country="United States")
    affiliation("himler-coal",MARTIN,"coal-org","Himler Coal Company","Founder and coal entrepreneur","professional_affiliation","1920",
                "Company appears in the record by early 1920; tenure not asserted","documented_prewar","probable",HIMLER_ID,
                "Martin Himler founded the Himler Coal Company before the Second World War; the index-file link is provisional.",
                "The nomination and memoir establish the business venture, not salary, a last civilian employer, or oil-industry work.",
                [pair,ref("himler-nps",support="supports"),ref("himler-book",support="supports")],B,confidence="medium",pub="publish_qualified",country="United States")
    claim("marttin-names",MARTTIN,"identity","The two Himler filings may be related but are not merged.",HIMLER_ID,HIMLER_ID,
          "No career sequence assigned to this filing.",[pair,ref("himler-book")],confidence="medium",pub="publish_qualified")

    krefs = [indexed(43),ref("hineman-senate",support="supports"),ref("hineman-nomination",support="supports"),ref("ksu-history")]
    knote = "The sources document a 1943 veterinary degree and service in the Army Veterinary Corps and OSS. They do not give the OSS entry date or prove the order of his military assignments. Farming dates from 1947."
    review(43,KALO,"Kalo A. Hineman","needs_temporal_review","high_confidence",KALO_ID,knote,krefs,
           "Find dated military orders and the personnel appointment; do not treat postwar farming or his college as an employer.",
           personnel_category="commissioned_army_officer",commissioned_officer=True)
    affiliation("hineman-kansas",KALO,"ksu-org","Kansas State University","Veterinary student; D.V.M., 1943","student","1943",
                "Degree year only, not a starting year","temporal_relation_uncertain","high_confidence",KALO_ID,
                "Kalo A. Hineman earned a veterinary degree in 1943 at the college now known as Kansas State University.",
                "The degree does not establish employment, graduation month, or when he first joined OSS.",krefs,A,pub="publish_qualified")
    affiliation("hineman-vet-corps",KALO,"vet-org","U.S. Army, Veterinary Corps","Captain, Army Veterinary Corps","military_assignment",None,
                "Service dates not stated","temporal_relation_uncertain","high_confidence",KALO_ID,
                "A Senate biography records Kalo Hineman as a captain in the Army Veterinary Corps and separately notes OSS service.",
                "The source does not establish that the Veterinary Corps service preceded the OSS appointment.",krefs,A,pub="publish_qualified")
    return dict(bundle_version=VERSION,reviewer="Before OSS page 208 Army and career reviewer",sources=sources,organizations=orgs,
                person_updates=people,research_attempts=attempts,affiliations=affs,claims=claims),decisions


if __name__ == "__main__":
    bundle,decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,state,note,bundle["reviewer"],VERSION) for cid,state,note in decisions)
