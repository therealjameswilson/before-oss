"""Review three previously queued profiles on page 231."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1141-p231-opening-"
OUTPUT = ROOT / "research/evidence-page231-opening_batch-1141_2026-11-30.json"
ARTHUR = "7fe2c6a4-996b-5747-b447-208b0fb99843"
WALTER = "2a3edd02-9557-5453-9131-7c7e64d66a92"
CYNTHIA = "b599c7fd-870c-5670-835d-3a3de8bc2142"


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index, _, _, _ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 373",
             locator="Printed p. 231; rows 6, 7 and 20"),
    ]
    docs = (
        ("house","https://www.congress.gov/111/crec/2010/03/22/156/44/CREC-2010-03-22.pdf#page=3",
         "Announcing the Passing of Arthur ‘Jibby’ Jibilian","Representative Bob Latta",
         "Congressional Record, U.S. House of Representatives","2010-03-22",
         "Physical p. 3, House remarks; identifies Arthur Jibilian as a Navy radio operator who volunteered for OSS",A),
        ("lulushi","https://edelweiss-assets.abovethetreeline.com/SKYH/supplemental/Donovans%20Devils%20TOC%20and%20extract.pdf#page=7",
         "Donovan’s Devils: OSS Commandos Behind Enemy Lines—Europe, World War II","Albert Lulushi",
         "Arcade Publishing",None,
         "Publisher excerpt, physical p. 7; Navy draft in March 1943 and recruitment during radioman training",C),
        ("jessel","https://api.pageplace.de/preview/DT0400.9781618116512_A34372913/preview-9781618116512_A34372913.pdf#page=17",
         "Class of ’31: A German-Jewish Émigré’s Journey across Defeated Germany","Walter Jessel; introduction by Brian E. Crim",
         "Academic Studies Press","2017-10-31",
         "Introduction, printed pp. xvii–xx (physical pp. 17–20): journalism, Army entry, SSU date, and Cynthia Jacobsen’s counterintelligence context",B),
        ("series","https://www.archives.gov/files/calendar/genealogy-series/2025-05-13-presentation-kamph.pdf#page=16",
         "Revealing Ties to Espionage in the Office of Strategic Services Records",None,
         "National Archives and Records Administration","2025-05-13",
         "Slide 16; RG 226, Entry A1-224, NAID 1593270, covers personnel files through circa 1962",A),
        ("cia","https://www.cia.gov/resources/csi/static/Intel-Officer-Bookshelf-Dec-2019.pdf#page=7",
         "Intelligence Officer’s Bookshelf","Hayden B. Peake","Studies in Intelligence, Central Intelligence Agency","2019-12",
         "Physical p. 7; review discusses Walter Jessel’s Army Counter Intelligence Corps work, not a wartime OSS appointment",B),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in docs)
    identity=("Lulushi and Representative Latta independently give the exact distinctive name Arthur Jibilian, "
              "the nickname Jibby, the Navy radio role and service with OSS in Yugoslavia. No rank has been inferred from the printed index.")
    timing=("Lulushi dates the Navy draft to March 1943 and explicitly places OSS recruitment during radio training. "
            "The remarks independently confirm the Navy-to-OSS sequence. The exact recruitment day, base or named school is not established.")
    people, attempts = [], []
    for row,pid,identity_status,status,note,query,outcome,limit,action,n in (
        (20,ARTHUR,"high_confidence","requires_archival_review",identity,
         "Arthur Jibilian, Art Jibilian and Jibby; congressional remarks, recruitment history, Navy radio training and prior civilian work.",
         "The Navy radio training placement when he volunteered for OSS is documented.",
         "No prior civilian role, employer or educational institution was identified; neither source supplies exact end dates for Navy training.",
         "Review Box 373 and Navy training documents for the base, exact dates and an earlier civilian occupation or school.",3),
        (7,WALTER,"probable","needs_identity_review",
         "A memoir introduction documents this exact name in Army intelligence and entry into the post-OSS Strategic Services Unit in February 1946. "
         "The personnel series extends beyond OSS's closing, but the printed Box 373 line does not itself link this postwar service or identify a wartime OSS appointment.",
         "Walter Jessel; prewar newspapers, Camp Ritchie, OSS, SSU, CIA book review, official records and the 1946 transfer.",
         "The introduction gives earlier journalism at The Palestine Post, TIME magazine and the Hartford Courant; the 1943 Army induction and 1946 SSU transfer are distinct.",
         "The earlier jobs are held pending the physical filing and correct entry point. FIAT in late 1945 does not become a pre-OSS assignment.",
         "Read Box 373 for the file's first effective appointment, SSU versus OSS affiliation, signed identity and transfer forms, and employment dates.",4),
        (6,CYNTHIA,"probable","needs_identity_review",
         "The memoir introduction records a Cynthia Jacobsen in X-2 during the postwar period and gives later Jessel context. "
         "Her own wartime appointment and independent link to the Box 373 personnel file have not been verified.",
         "Cynthia Jessel, Cynthia Jacobsen; X-2, SSU and original OSS appointment searches, prior civilian work.",
         "The memoir supports postwar counterintelligence context for the candidate, not her intake date or any previous employer.",
         "The surname relationship is not a principal identifier, and another employee’s timeline is not transferred to her.",
         "Look for her own signed X-2 appointment or transfer and earlier employment questionnaire in Box 373.",3),
    ):
        extra=dict(name_variants=["Arthur Jibby Jibilian"]) if pid==ARTHUR else {}
        people.append(dict(person_id=pid,identity_status=identity_status,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="medium" if pid==ARTHUR else "high",**extra))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=2,
                             started_at=DATE+"T06:08:00-05:00",completed_at=DATE+"T06:14:00-05:00",
                             query_text=f"Printed p. 231/{row}, Box 373: {query}",query_variant_type="documentary_affiliation_and_scope",
                             outcome="source_reviewed",sources_reviewed=n,research_notes=outcome,
                             rejection_reasons=limit,next_action=action,research_agent_version=P+"v1"))
    org=P+"navy"
    organizations=[dict(key=org,organization_id="3960fa8e-a551-56cf-8305-b2b9e4961b9d",
                        canonical_name="United States Navy",historical_name="United States Navy",organization_type="military service",
                        sector="military",country="United States",aliases=["U.S. Navy","Navy"],
                        normalization_notes="Existing canonical organization reused; the source wording Navy is preserved on the affiliation.")]
    key=P+"navy-radio-training"
    affiliation=dict(key=key,person_id=ARTHUR,organization_key=org,organization_name_as_found="Navy",
                     role_title="Navy radioman in training",relationship_type="military_assignment",
                     date_precision="Drafted March 1943; still in training at recruitment; exact dates unknown",
                     immediate_pre_oss=True,last_civilian_pre_service=False,pre_oss_temporal_basis="explicit_immediate",
                     identity_confidence="high_confidence",claim_confidence="high",source_quality=C,
                     publication_status="published",research_notes=timing)
    claim=dict(key=key+"-claim",person_id=ARTHUR,affiliation_key=key,claim_type="immediate_pre_oss_affiliation",
               claim_text="Arthur Jibilian volunteered for OSS while training as a radioman in the United States Navy.",
               evidence_paraphrase="Lulushi places recruitment at his Navy base during radio training. House remarks independently identify Navy radio work and the OSS volunteer sequence.",
               identity_match_assessment=identity,temporal_assessment=timing,match_notes=identity,
               claim_confidence="high",source_quality=C,publication_status="published",
               sources=[ref("lulushi"),ref("house"),ref("index",support_type="context_only",locator_override="Printed p. 231/20, Box 373")])
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 231 documentary reviewer",sources=sources,organizations=organizations,
                affiliations=[affiliation],claims=[claim],person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
