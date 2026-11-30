"""Record item-level reviews of four page-221 cases."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source

DATE = "2026-11-30"
P = "b1131-p221-documentary-"
OUTPUT = ROOT / "research/evidence-page221-documentary_batch-1131_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1131_page221_documentary.csv"
HUMM = "d82f409e-091e-5e42-9e06-634ac6a1b120"
HUNG = "ed848042-985f-5dce-939b-2938b202f8ac"
ALLAN = "fb4d3a98-f62c-501a-a77f-54e68cefc3d4"
ED = "1c9d9383-9dc1-51a4-ac6a-5e0418db3d59"
IDENTITIES = {
    HUMM: "The distinctive name, rank of major and French affiliation agree between the personnel index and an OSS award-board entry. The French defense archive independently identifies a resistance dossier for Alfred Humm.",
    HUNG: "The Army entry agrees with the full indexed name and a nonshared protected field. His Eastern Kentucky University interviews independently corroborate 1942 Army entry, Signal Corps service and later OSS assignment.",
    ALLAN: "The indexed spelling Allan O. agrees with the distinctive expanded name Allan Oakley in the archived 1968 career statement and the official congressional biography. Both place him in the same wartime Naval Reserve and OSS assignment.",
    ED: "Congressional sources identify a wartime OSS journalist with the same name. The ungraded index row has no initials or private comparison field, and lacks an additional link to this writer's prior postings.",
}


def build():
    idx, army, _, codes = official()
    sources = [
        dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 357–358",
             locator="Printed p. 221, rows 1, 6, 20 and 27"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT; protected comparison for Robert L. Hungarland"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 171; civilian code 1-41, Telegraph operators"),
    ]
    specs = (
        ("shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf",
         "Dossiers individuels des agents des réseaux, GR 28 P 4","Service historique de la Défense",
         "Service historique de la Défense, Vincennes",None,"GR 28 P 4 24/21; file dated 1945; cross-reference GR 16 P 299299.",A),
        ("oss-board","https://documents3.theblackvault.com/documents/jfkfiles/NARA-Oct2017/NARA-Nov-2017/104-10165-10120.pdf",
         "OSS award-board records: SI Branch, Major Alfred Humm","Office of Strategic Services",
         "National Archives JFK records release, copy hosted by The Black Vault",None,
         "SI Branch, Legion of Merit table, Major Alfred Humm row; refers to French DGER assignment and OSS cooperation.",A),
        ("shd-dger","https://www.servicehistorique.sga.defense.gouv.fr/ark/35916",
         "Archives du commissariat national à l'intérieur (CFLN)","Service historique de la Défense",
         "Service historique de la Défense",None,"Collection history; expands DGER and places the service in 1944–45.",A),
        ("oh1","https://oralhistory.eku.edu/items/show/3324","Interview with Robert Hungarland, part one",
         "Robert Hungarland; interviewed by Ruth Flint Graybar","Eastern Kentucky University, William H. Berge Oral History Center",
         "1986-03-18","1986 OH 033; public description and topical index for civilian career.",B),
        ("oh2","https://oralhistory.eku.edu/items/show/3325","Interview with Robert Hungarland, part two",
         "Robert Hungarland; interviewed by Ruth Flint Graybar","Eastern Kentucky University, William H. Berge Oral History Center",
         "1986-03-19","1986 OH 034; public description gives 1942 Signal Corps entry.",B),
        ("oh3","https://oralhistory.eku.edu/items/show/3326","Interview with Robert Hungarland, part three",
         "Robert Hungarland; interviewed by Ruth Flint Graybar","Eastern Kentucky University, William H. Berge Oral History Center",
         "1986-03-19","1986 OH 035; public description places the later OSS communications service.",B),
        ("nixon","https://www.nixonlibrary.gov/sites/default/files/virtuallibrary/documents/whsfreturned/WHSF_Box_06/WHSF6-09.pdf",
         "Allan Oakley Hunter: professional and government service","Allan Oakley Hunter",
         "Richard Nixon Presidential Library and Museum","1968-11-15",
         "White House Special Files, Box 6, Folder 9; dated résumé, entries for 1940–44 and 1944–46.",A),
        ("house","https://history.house.gov/People/Detail/15488",
         "HUNTER, Allan Oakley","U.S. House of Representatives","History, Art & Archives",None,
         "Biography; sequence of FBI employment, Navy Reserve duty with OSS, and postwar law practice.",A),
        ("ed-record","https://www.govinfo.gov/content/pkg/GPO-CRECB-1968-pt6/pdf/GPO-CRECB-1968-pt6-1-3.pdf",
         "Congressional Record, March 18, 1968: Edward Hunter career statement",
         "U.S. Congress","Government Publishing Office","1968-03-18",
         "Career description for Edward Hunter, foreign correspondent, including his 1931–36 International News Service work.",A),
        ("ed-context","https://www.govinfo.gov/content/pkg/SERIALSET-12934_01_00-003-0014-0000/pdf/SERIALSET-12934_01_00-003-0014-0000.pdf",
         "Report on emergency detention hearings: Edward Hunter testimony",
         "U.S. House of Representatives","Government Publishing Office",None,
         "Section on Edward Hunter's testimony; identifies him as an OSS wartime propaganda specialist.",A),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in specs)
    sources[3]["archival_identifier"] = "GR 28 P 4 24/21; GR 16 P 299299"
    sources[4]["document_number"] = "104-10165-10120"
    orgs = [
        dict(key=P+"dger",canonical_name="Direction générale des études et recherches",
             historical_name="Direction générale des études et recherches",aliases=["DGER"],
             organization_type="French government intelligence service",sector="federal_government",country="France"),
        organization(P+"signal","U.S. Army Signal Corps","military branch","military",
                     organization_id="c9b8be66-eb31-5474-b91a-69b2e08cabe2",
                     aliases=["United States Army Signal Corps","Army Signal Corps"],
                     normalization_notes="The historical branch name in the scholarly source is preserved. It is modeled as a military assignment, not a civilian employer."),
        organization(P+"fbi","Federal Bureau of Investigation","federal law-enforcement agency","federal_government",
                     organization_id="e88a4c18-5e0d-58aa-9ed4-787529fac74f",aliases=["FBI"],
                     normalization_notes="Existing canonical organization reused; federal government service remains separate from private employment."),
    ]
    orgs[1]["historical_name"] = "Army Signal Corps"
    people, attempts, affiliations, claims = [], [], [], []

    def add(key,pid,org,found,role,kind,confidence,quality,basis,claim_type,statement,evidence,timing,refs,
            *,start=None,end=None,precision=None,last_civilian=False):
        qualified = confidence=="medium" or basis=="temporal_relation_uncertain"
        state = "publish_qualified" if qualified else "published"
        identity = "confirmed" if pid==HUNG else "high_confidence"
        affiliations.append(dict(key=P+key,person_id=pid,organization_key=P+org if org else None,
                                 organization_name_as_found=found,role_title=role,relationship_type=kind,
                                 employer_name_status="named" if kind=="employment" else None,
                                 start_date=start,end_date=end,date_precision=precision,last_civilian_pre_service=last_civilian,
                                 pre_oss_temporal_basis=basis,identity_confidence=identity,
                                 claim_confidence=confidence,source_quality=quality,publication_status=state,research_notes=timing))
        claims.append(dict(key=P+key+"-claim",person_id=pid,affiliation_key=P+key,claim_type=claim_type,
                           claim_text=statement,evidence_paraphrase=evidence,identity_match_assessment=IDENTITIES[pid],
                           temporal_assessment=timing,match_notes=IDENTITIES[pid],claim_confidence=confidence,source_quality=quality,
                           publication_status=state,sources=[dict(source_key=P+"index",support_type="context_only"),
                           *(dict(source_key=P+s,support_type="supports" if support else "context_only") for s,support in refs)]))

    add("humm-dger",HUMM,"dger","DGER","French major assigned to DGER","government_assignment","medium",A,
        "temporal_relation_uncertain","other_pre_oss_affiliation",
        "An OSS award-board record identifies Major Alfred Humm's assignment to the French DGER and describes cooperation with OSS.",
        "The board records him as assigned to a French intelligence service. The French defense archive confirms the agency's period and separately identifies Humm's dossier.",
        "This is evidence of a French assignment, not American employment or a formal OSS transfer. The date of his appointment and the earliest OSS contact are not given.",
        (("oss-board",True),("shd",False),("shd-dger",False)),precision="Agency was active in 1944–45; personal dates unstated")
    add("hung-signal",HUNG,"signal","Army Signal Corps","Signal Corps serviceman","military_assignment","high",B,
        "documented_prewar","other_pre_oss_affiliation",
        "Robert L. Hungarland entered the U.S. Army Signal Corps in 1942 before joining OSS communications units.",
        "Parts two and three of the university's interview series distinguish Army Signal Corps entry from subsequent OSS communications work.",
        "The Army record corroborates 1942 entry, but the archived interview descriptions do not establish the final Signal Corps unit or exact OSS transfer date.",
        (("oh2",True),("oh3",True),("army",False)),start="1942-11-04",precision="Army entry date only; branch documented in interview description")
    add("hung-telegraph",HUNG,None,None,"Telegraph operator (Army-recorded category)","unknown","high",A,
        "temporal_relation_uncertain","occupation",
        "Hungarland's November 4, 1942 Army entry records the civilian occupational category telegraph operators.",
        "The fixed-width record supplies the civilian code; the Army codebook provides its contemporary meaning.",
        "This is one dated coded observation, not an employment record. Western Union appears as a topic in a career interview, but no earlier Western Union employment is established from the index.",
        (("army",True),("codes",True),("oh1",False)),start="1942-11-04",end="1942-11-04",precision="One dated Army observation")
    add("allan-fbi",ALLAN,"fbi","Federal Bureau of Investigation","FBI special agent","employment","high",A,
        "strongly_date_bounded","last_civilian_pre_service",
        "Allan Oakley Hunter worked for the FBI from 1940 to 1944, his last documented civilian employer before Naval Reserve service with OSS.",
        "His dated government résumé and the congressional biography independently place the FBI job before the Naval Reserve assignment.",
        "Both records place the transition in 1944 but do not give the days or a separate pre-OSS naval posting. The FBI job is not labeled a direct military-to-OSS transfer.",
        (("nixon",True),("house",True)),start="1940",end="1944",precision="Years reported in both sources",last_civilian=True)

    rows = (
        (1,357,HUMM,"high_confidence","needs_temporal_review","Alfred Humm, French Major; SHD dossier, OSS award record and DGER chronology",
         "French agency assignment and collaboration are supported; U.S. employment and transfer are not shown.",
         "Read SHD GR 28 P 4 24/21 and GR 16 P 299299 for earlier branch and appointment dates.",("shd","oss-board","shd-dger")),
        (6,357,HUNG,"confirmed","occupation_only_found","Robert L. Hungarland; protected comparison, occupational code and EKU interview parts one to three",
         "The Army code identifies an earlier occupation, not a payroll employer. The interview catalog gives Army service before OSS but its civilian topic tag is not an employment narrative.",
         "Listen to part one for explicitly dated Western Union work, and parts two and three for the actual OSS transfer and unit.",("army","codes","oh1","oh2","oh3")),
        (20,358,ALLAN,"high_confidence","verified_employer_found","Allan O. / Allan Oakley Hunter; White House résumé and congressional biography",
         "Two official sources agree on civilian FBI employment ending in 1944 and Naval Reserve/OSS duty; the latter is not another civilian employer.",
         "Locate dated Naval Reserve orders and OSS appointment to distinguish same-year sequence from immediate assignment.",("nixon","house")),
        (27,358,ED,"probable","needs_identity_review","Edward Hunter; congressional records, foreign press work and wartime OSS",
         "Credible records support the journalist's 1920s and 1930s press jobs and wartime OSS service. None explicitly bridges the uninitialed index filing or identifies a second independent feature of its subject. The press jobs remain leads, not profile claims.",
         "Compare the Box 358 jacket against the journalist's career statement, birth year and wartime work before attaching the contemporary employers.",("ed-record","ed-context")),
    )
    for row,box,pid,identity,status,query,note,step,refs in rows:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=IDENTITIES[pid],
                           research_status=status,manual_review_required=True,next_action=action,
                           archival_review_priority="high" if pid==ED else "medium",
                           **({"name_variants":["Allan Oakley Hunter"]} if pid==ALLAN else {})))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=2,started_at=DATE+"T03:12:00-05:00",completed_at=DATE+"T03:22:00-05:00",
                             query_text=f"Printed p. 221/{row}: {query}.",query_variant_type="page221_documentary_review",
                             outcome="source_reviewed",sources_reviewed=1+len(refs),
                             research_notes=note+" Consulted: "+", ".join(P+s for s in refs)+".",
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 221 documentary reviewer",sources=sources,
                organizations=orgs,person_updates=people,research_attempts=attempts,affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match","a1ff8128-2360-5304-b03b-e80c6822e18c","accepted",IDENTITIES[HUNG],
                         "Before OSS page 221 documentary reviewer",P+"v1"))
