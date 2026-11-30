"""Replay the first three new documentary reviews on printed page 218."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1128-p218-opening-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 218 opening reviewer"
OUTPUT = ROOT / "research/evidence-page218-opening_batch-1128_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1128_page218_opening.csv"
CECIL = "f3654823-475e-50fd-9101-97b2967f6ca8"
RICHARD = "061e488c-c2e6-57eb-9fcd-cf0cf458e683"
WESTON = "d6fc8cd7-1dec-5892-add2-4f8d1423b787"
ARMY_CANDIDATE = "4392680e-1a4f-563d-993b-23ae8c0553f4"
CECIL_ID = ("The index truncates the distinctive compound given name to Cecil De Blaqu. The National Academy records the full form "
            "Cecil de Blaquiere Howard for the sculptor, and Brookgreen Gardens separately describes the same sculptor's OSS attachment.")
RICHARD_ID = ("The surname, given name and H. initial agree with Richard Hubbard Howland. The Athens archive fixes the archaeologist's "
              "Wellesley dates and the Society of Architectural Historians independently describes Wellesley and his OSS service.")
WESTON_ID = ("The Army row with the same protected identifier spells the name Weston Howland Jr. It omits the C.; Junior is a suffix, "
             "not a competing middle initial. The birth-year field agrees with the institutional obituary, which independently reports his Army and OSS service.")


def build():
    idx, army, tech, _ = official()
    sources = [dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 352–353",
                    locator="Printed pp. 218/7, /36, /37; visually reviewed; protected values omitted"),
               dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; Army entry of July 16, 1943, protected values omitted"),
               dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; date and birth-year field layout")]
    materials = (
        ("brookgreen","https://tfaoi.org/aa/9aa/9aa361.htm","Red, White, and Blue: American Sculpture for and by Veterans",
         "Robin R. Salmon","Resource Library, reprinted with permission from Brookgreen Gardens","2010-06-17",
         "Cecil Howard paragraph; American Red Cross in France during WWII and OSS attachment in 1943",B),
        ("academy","https://nationalacademy.emuseum.com/internal/media/logodispatcher/Complete%20List%20of%20NAs.pdf",
         "Complete List of National Academicians, 1826–2026","National Academy of Design","National Academy of Design",None,
         "Cecil de Blaquiere Howard entry, full name only; listed honors do not constitute earlier employment",B),
        ("howland-archive","https://www.ascsa.edu.gr/index.php/archives/richard-hubbard-howland-finding-aid",
         "Richard Hubbard Howland Papers","Archives of the American School of Classical Studies at Athens",
         "American School of Classical Studies at Athens",None,"Biographical note, Wellesley 1939–1942 and early archaeology program",B),
        ("howland-sah","https://sah.org/wp-content/uploads/2025/09/2007-vol-51-no-1-6.pdf",
         "Society of Architectural Historians Newsletter: Richard Hubbard Howland","Society of Architectural Historians",
         "Society of Architectural Historians","2007-02","February issue, memorial; Wellesley, doctoral work, Norton Fellowship and OSS",B),
        ("whoi","https://www.whoi.edu/who-we-are/about-us/people/obituary/weston-dusty-howland-jr/",
         "Weston ‘Dusty’ Howland Jr.","Woods Hole Oceanographic Institution","Woods Hole Oceanographic Institution","2009-05",
         "Memorial, Milton Academy, Army entry, and OSS; distinguishes Harvard degree and business as postwar",B),
        ("gazette","https://vineyardgazette.com/obituaries/2009/05/14/dusty-howland-85-was-island-conservationist",
         "Dusty Howland, 85, Was an Island Conservationist","Vineyard Gazette","Vineyard Gazette","2009-05-14",
         "Early life paragraph; Milton Academy, enlistment, officer candidate school and wartime OSS",C),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)
    orgs = [
        dict(key=P+"red-cross",organization_id="08dc57ba-b5cb-549c-99cd-5e0ced0edb1e",canonical_name="American Red Cross",
             historical_name="American Red Cross",aliases=["American National Red Cross","Red Cross"],organization_type="humanitarian nonprofit",
             sector="labor_nonprofit_and_religion",city="Washington",state_or_region="District of Columbia",country="United States",
             normalization_notes="The historical name is preserved. A documented role does not establish whether the relationship was paid employment or volunteer service."),
        dict(key=P+"wellesley",organization_id="4d27bf23-407b-52dc-8d4a-5862f301b835",canonical_name="Wellesley College",
             historical_name="Wellesley College",aliases=["Wellesley"],organization_type="college",sector="academia_and_research",
             city="Wellesley",state_or_region="Massachusetts",country="United States",
             normalization_notes="Student attendance is kept separate from employment and does not make the college an employer."),
        dict(key=P+"ascsa",organization_id="29abce5d-fe96-5ed8-beb4-93560d4604cb",canonical_name="American School of Classical Studies at Athens",
             historical_name="American School of Classical Studies",aliases=["American School of Classical Studies in Greece"],
             organization_type="archaeological research and educational institution",sector="academia_and_research",city="Athens",country="Greece",
             normalization_notes="A faculty appointment is separate from fellowship, attendance and excavation participation."),
        dict(key=P+"milton",canonical_name="Milton Academy",historical_name="Milton Academy",organization_type="school",
             sector="academia_and_research",city="Milton",state_or_region="Massachusetts",country="United States"),
        dict(key=P+"army-org",organization_id="24cec6d5-c3cc-5dc4-b8c9-10ef805535e9",canonical_name="United States Army",
             historical_name="United States Army",aliases=["U.S. Army","Army of the United States"],organization_type="military branch",
             sector="military",country="United States",normalization_notes="Military assignment remains distinct from civilian employment."),
    ]
    people, attempts, affiliations, claims = [], [], [], []

    for row,box,pid,ident,status,q,action,refs,variants in (
        (7,352,CECIL,CECIL_ID,"needs_temporal_review","Cecil De Blaqu, Cecil de Blaquiere Howard, sculptor, OSS and World War II Red Cross",
         "Find the 1943 attachment orders and any 1940–43 affiliations; do not infer continuous Red Cross service.",("brookgreen","academy"),["Cecil de Blaquiere Howard"]),
        (36,353,RICHARD,RICHARD_ID,"documented_prewar_employer_found","Richard H. and Richard Hubbard Howland, Wellesley, classical archaeology and OSS",
         "Check Wellesley departure and OSS appointment; the named teaching role is not necessarily the immediate predecessor.",("howland-archive","howland-sah"),["Richard Hubbard Howland"]),
        (37,353,WESTON,WESTON_ID,"needs_temporal_review","Weston C. Howland Jr., Weston Howland Jr., Milton Academy, Army, wartime OSS and oil namesakes",
         "Find the OCS school/unit and OSS transfer orders; do not backdate postwar business or associate an oil namesake with this filing.",("army","tech","whoi","gazette"),["Weston Howland Jr."]),
    ):
        next_action = f"Review Box {box}. {action}"
        flags = dict(personnel_category="commissioned_army_officer",commissioned_officer=True) if pid==WESTON else {}
        people.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=ident,name_variants=variants,
                           research_status=status,manual_review_required=True,archival_review_priority="medium",next_action=next_action,**flags))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f"Printed p. 218/{row}: {q}.",query_variant_type="page218_institutional_and_protected_comparison",
                             attempt_number=1,started_at=DATE+"T01:56:00-05:00",completed_at=DATE+"T02:02:00-05:00",
                             outcome="source_reviewed",sources_reviewed=1+len(refs),research_notes=ident,next_action=next_action,research_agent_version=VERSION))

    ids = {CECIL: CECIL_ID, RICHARD: RICHARD_ID, WESTON: WESTON_ID}

    def add(key,pid,organization,as_found,kind,role,statement,sequence,quality,refs,**extra):
        key = P+key
        identity = ids[pid]
        affiliations.append(dict(key=key,person_id=pid,organization_key=P+organization,organization_name_as_found=as_found,
                                 role_title=role,relationship_type=kind,pre_oss_temporal_basis="documented_prewar",
                                 identity_confidence="high_confidence",claim_confidence="high",source_quality=quality,
                                 publication_status="published",research_notes=sequence,**extra))
        links = [dict(source_key=P+k,support_type="supports" if supports else "context_only") for k,supports in refs]
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=sequence,identity_match_assessment=identity,temporal_assessment=sequence,
                           source_quality=quality,claim_confidence="high",publication_status="published",match_notes=identity,
                           sources=[*links,dict(source_key=P+"index",support_type="context_only")]))

    add("cecil-relief",CECIL,"red-cross","American Red Cross","professional_affiliation","Relief work in France",
        "Cecil de Blaquiere Howard did relief work with the American Red Cross in France early in World War II.",
        "The curator distinguishes the WWII American Red Cross role from WWI French Red Cross work and from a 1943 OSS attachment. There is no dated immediate predecessor or pay record.",
        B,(("brookgreen",True),("academy",False)),country="France",date_precision="Early WWII, before the 1943 OSS attachment; tenure unknown")
    add("richard-wellesley",RICHARD,"wellesley","Wellesley College","employment","Art history teacher",
        "Richard Hubbard Howland taught art history at Wellesley College from 1939 to 1942.",
        "The archive dates the teaching position and the society memorial independently places it before his OSS work. Neither records a direct transfer or excludes other duties before OSS.",
        B,(("howland-archive",True),("howland-sah",True)),start_date="1939",end_date="1942",date_precision="Calendar years only",
        city="Wellesley",state_or_region="Massachusetts",country="United States",employer_name_status="named")
    add("richard-fellow",RICHARD,"ascsa","American School of Classical Studies","professional_affiliation","Norton Fellow in archaeology",
        "Howland held a Norton Fellowship for Agora excavation under the American School of Classical Studies at Athens.",
        "The society memorial dates this fellowship to 1933–1936. Broader residency or study in Greece is not treated as fellowship tenure or payroll employment.",
        B,(("howland-sah",True),("howland-archive",False)),start_date="1933",end_date="1936",date_precision="Years of Norton Fellowship stated by the society",city="Athens",country="Greece")
    add("weston-milton",WESTON,"milton","Milton Academy","student","Student",
        "Weston Howland Jr. attended Milton Academy and joined the Army after graduation.",
        "The institution and newspaper agree on school before enlistment; the Army entry supplies a July 1943 bound. Neither records his graduation day or a job at Milton Academy.",
        B,(("whoi",True),("gazette",True),("army",False)),date_precision="Graduation preceded the July 1943 Army record; exact dates unknown",
        city="Milton",state_or_region="Massachusetts",country="United States")
    add("weston-army",WESTON,"army-org","Army","military_assignment","Army enlistee and officer candidate",
        "Howland entered the Army before his wartime OSS service; a contemporary Army entry is dated July 16, 1943.",
        "The newspaper places officer candidate training after Army entry and before overseas wartime service. The OCS branch, unit, transfer instrument and OSS reporting date remain unknown. Later work in investment and textiles is not backdated.",
        A,(("army",True),("tech",False),("whoi",True),("gazette",True)),start_date="1943-07-16",
        date_precision="Army entry day recorded; no date or unit for the later transfer",country="United States")
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,organizations=orgs,
                person_updates=people,research_attempts=attempts,affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",ARMY_CANDIDATE,"accepted",WESTON_ID,REVIEWER,VERSION))
