"""Replay the initial documentary review of Lieutenant Lloyd V. Jacquet."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, organization, source

DATE = "2026-11-30"
P = "b1138-p228-jacquet-"
OUTPUT = ROOT / "research/evidence-page228-opening_batch-1138_2026-11-30.json"
PERSON = "23b2eaf9-e57a-5e96-be24-1b6e81549f7f"
C = "C_reputable_contemporary_or_scholarly"
MATCH = (
    "The 1942 Foreign Service Journal identifies the distinctive name Lloyd Victor Jacquet of New York, expanding "
    "the indexed V. initial. Naval officer Pierre Boucheron's wartime notes independently identify Lieutenant Lloyd "
    "Jacquet of the U.S. Naval Reserve, agreeing with the printed lieutenant grade. Contemporary trade notices "
    "describe the same unusual name in linked New York radio and publicity roles. No OSS intake or transfer order was located."
)
ACTION = (
    "Review Box 368 for his first OSS appointment and the exact relation of the Foreign Service, Naval Reserve, "
    "and civilian work. Check the dates of any later publishing work separately."
)


def build():
    index, _, _, _ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 368",
                    locator="Printed p. 228, row 3: Lloyd V Jacquet, Lt.")]
    material = (
        ("trade1922",
         "https://upload.wikimedia.org/wikipedia/commons/e/e3/Editor_and_Publisher_1922-04-22-_Vol_54_Iss_47_%28IA_sim_editor-publisher_1922-04-22_54_47%29.pdf#page=58",
         "Editor & Publisher, April 22, 1922",None,"Editor & Publisher; digitized issue preserved by Internet Archive",
         "1922-04-22","Vol. 54, no. 47, printed and physical p. 58; New York Evening Mail appointment",C),
        ("trade1924",
         "https://upload.wikimedia.org/wikipedia/commons/e/ec/Editor_and_Publisher_1924-05-17-_Vol_56_Iss_51_%28IA_sim_editor-publisher_1924-05-17_56_51%29.pdf#page=26",
         "Editor & Publisher, May 17, 1924",None,"Editor & Publisher; digitized issue preserved by Internet Archive",
         "1924-05-17","Vol. 56, no. 51, printed p. 24 (physical p. 26), With the Advertisers",C),
        ("foreign","https://afsa.org/sites/default/files/fsj-1942-12-december_0.pdf#page=10",
         "Action in North Africa","Henry S. Villard, U.S. Department of State",
         "The Foreign Service Journal / American Foreign Service Association","1942-12",
         "Vol. 19, no. 12, physical p. 10; identifies Lloyd Victor Jacquet among the newly arrived control officers",B),
        ("naval","https://acrossthemargin.com/the-captain/",
         "The Captain","Robert Boucheron, reproducing Pierre H. Boucheron's notes",
         "Across the Margin","2015-10-28","Quotation from The Story of a Naval Reservist: Paris passage identifies Lt. Lloyd Jacquet, USNR",C),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in material)
    orgs = [
        organization(P+"mail","New York Evening Mail","newspaper","journalism_and_media",city="New York",
                     state_or_region="New York",
                     normalization_notes="New York Evening Mail is the fuller contemporary 1922 name; the 1924 notice calls it the old New York Mail."),
        organization(P+"westinghouse","Westinghouse Electric","company","business_and_industry",
                     normalization_notes="Historical name as printed in 1924. The particular division, legal suffix, or modern successor is not assigned."),
        organization(P+"carbon","National Carbon Company","company","business_and_industry",
                     normalization_notes="The 1924 notice expressly names the company's Radio Division. No modern corporate identity is substituted."),
    ]
    records = (
        ("mail","New York Evening Mail","Assistant editor, radio page and magazine", "1922-04-22",None,
         "Appointment reported in April 1922; tenure endpoints not established",
         "An April 1922 trade notice reports Lloyd Jacquet's appointment as assistant editor of the radio page and magazine at the New York Evening Mail.",
         "The April 22 issue names Jacquet and reports the appointment to both the daily radio page and weekly radio magazine.",
         "The 1922 notice predates OSS. In May 1924 the journal describes his Mail role in the past tense. No exact exit or promotion date is established.",
         ("trade1922","trade1924")),
        ("westinghouse","Westinghouse Electric",None,None,None,
         "Recent prior affiliation reported in May 1924; dates and job title unknown",
         "A May 1924 trade notice says Lloyd Jacquet had recently worked with Westinghouse Electric.",
         "The notice lists Westinghouse Electric as a recent affiliation while reporting his new position elsewhere; it gives no job title.",
         "His association is earlier than the May 1924 report. The precise start and end dates, role, and formal company division are unknown.",
         ("trade1924",)),
        ("carbon","National Carbon Company's Radio Division","Head of publicity section","1924-05-17",None,
         "Appointment reported in May 1924; tenure endpoints not established",
         "In May 1924, Editor & Publisher reported that Lloyd Jacquet had been placed in charge of publicity for the National Carbon Company's Radio Division.",
         "The trade notice names the company, division and responsibility for the publicity section.",
         "The May 1924 notice predates OSS. It gives the report date, not the start day, length of service, or immediate pre-OSS predecessor.",
         ("trade1924",)),
    )
    affiliations, claims = [], []
    for tag,printed,role,start,end,precision,statement,paraphrase,timing,refs in records:
        key = P+"work-"+tag
        place = {"city":"New York","state_or_region":"New York"} if tag=="mail" else {}
        affiliations.append(dict(key=key,person_id=PERSON,organization_key=P+tag,organization_name_as_found=printed,
                                 role_title=role,occupation=role,relationship_type="employment",employer_name_status="named",
                                 start_date=start,end_date=end,date_precision=precision,country="United States",**place,
                                 pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",
                                 claim_confidence="high",source_quality=C,publication_status="published",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=PERSON,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=paraphrase,identity_match_assessment=MATCH,
                           match_notes=MATCH,temporal_assessment=timing,claim_confidence="high",source_quality=C,
                           publication_status="published",sources=[dict(source_key=P+s) for s in refs]+
                           [dict(source_key=P+s,support_type="context_only") for s in ("index","foreign","naval")]))
    update = dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=MATCH,
                  name_variants=["Lloyd Victor Jacquet"],research_status="documented_prewar_employer_found",
                  manual_review_required=True,archival_review_priority="medium",next_action=ACTION)
    attempt = dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",attempt_number=1,
                   started_at=DATE+"T05:13:00-05:00",completed_at=DATE+"T05:19:00-05:00",
                   query_text="Printed p. 228/3: Lt. Lloyd V Jacquet, Lloyd Victor Jacquet; New York radio press, North Africa control officers, and U.S. Navy recollections.",
                   query_variant_type="contemporary_trade_notices_and_diplomatic_and_naval_identity",outcome="source_reviewed",
                   sources_reviewed=5,research_notes="Two contemporary trade notices support three earlier named organizations. State and naval references help bridge the distinctive name and rank.",
                   rejection_reasons="Later publishing and wartime assignments are not asserted as immediate predecessors. The exact OSS recruitment date was not found.",
                   next_action=ACTION,research_agent_version=P+"v1")
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 228 documentary reviewer",sources=sources,
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=[update],research_attempts=[attempt])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
