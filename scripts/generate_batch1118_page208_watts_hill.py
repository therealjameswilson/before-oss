"""Replay the Watts Hill review with corporate and federal roles kept separate."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE

P = "b1118-p208-watts-hill-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page208-watts-hill_batch-1118_2026-11-29.json"
PERSON = "25c1257e-334b-576f-864c-c344c1596700"
IDENTITY = ("The printed p. 208 row gives Watts Hill. The state history uses both Watts Hill and George Watts Hill "
            "and identifies his early intelligence appointment. Platt independently reports the precise COI/OSS transition, "
            "and both Durham directories give the same distinctive full name in the relevant business context. "
            "This does not resolve separately indexed Hill profiles with abbreviated forenames or initials.")
NEXT = ("Review Box 334 for the exact individual COI-to-OSS transition and Navy appointment terms. Search corporate records "
        "for civilian tenure and pay; the earlier bank and insurer titles do not establish the last civilian employer.")
MATERIALS = (
    ("state", "https://www.dncr.nc.gov/blog/2016/10/27/george-watts-hill-tar-heel-cloak",
     "George Watts Hill, Tar Heel in Cloak", "North Carolina Department of Natural and Cultural Resources",
     "North Carolina Department of Natural and Cultural Resources", "2016-10-27",
     "Wartime appointment paragraph; Watts Hill and George Watts Hill both used", B),
    ("platt", "https://northcarolinahistory.org/commentary/a-tar-heel-in-cloak-george-watts-hill-interventionism-and-the-shadow-war-against-hitler/",
     "A Tar Heel in Cloak: George Watts Hill, Interventionism, and the Shadow War Against Hitler",
     "Rorin Platt", "North Carolina History Project", None,
     "Navy work, March 1942 COI executive appointment, June reorganization, and later OSS role", C),
    ("order", "https://www.presidency.ucsb.edu/documents/order-establishing-the-office-strategic-services",
     "Order Establishing the Office of Strategic Services", "Franklin D. Roosevelt", "The American Presidency Project, UC Santa Barbara",
     "1942-06-13", "Paragraph 1, COI redesignation and transfer to the Joint Chiefs of Staff", A),
    ("dir39", "https://lib.digitalnc.org/nanna/record/25127/files/dirdurham_007872_000001.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0",
     "Hill's Durham City Directory, 1939", "Hill Directory Company", "DigitalNC, North Carolina Digital Heritage Center",
     "1939", "Business entry for Durham Bank & Trust Co.; George Watts Hill, president; DigitalNC record 25127", C),
    ("dir41", "https://lib.digitalnc.org/nanna/record/25134/files/dirdurham_012177_000001.pdf?registerDownload=1&version=1&withMetadata=0&withWatermark=0",
     "Hill's Durham City Directory, 1941", "Hill Directory Company", "DigitalNC, North Carolina Digital Heritage Center",
     "1941", "Durham Bank & Trust Co. and Home Security Life Insurance Co. business entries; DigitalNC record 25134", C),
)


def build():
    index, *_ = official()
    sources = [dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 334",
                    locator="Printed p. 208/15, Box 334, Watts Hill; original columns retained")]
    sources.extend(dict(source(P+k,url,title,author,repo,day,loc,q),access_date=DATE)
                   for k,url,title,author,repo,day,loc,q in MATERIALS)
    orgs = [
        dict(key=P+"coi",organization_id="70915c6a-2d7e-51e7-b1c5-55de6a714851",
             canonical_name="Office of the Coordinator of Information",historical_name="Coordinator of Information",
             aliases=["COI"],organization_type="federal intelligence and information office",sector="federal_government",
             active_dates="1941-07-11 to 1942-06-13",
             normalization_notes="A separate predecessor whose functions were divided between OSS and OWI; no individual transfer follows from institutional succession."),
        dict(key=P+"navy",organization_id="3960fa8e-a551-56cf-8305-b2b9e4961b9d",
             canonical_name="United States Navy",historical_name="United States Navy",aliases=["U.S. Navy","Navy"],
             organization_type="military service",sector="military",country="United States",active_dates="1794-present",
             normalization_notes="Existing canonical organization reused; the source wording Navy is preserved on the affiliation."),
        dict(key=P+"bank",canonical_name="Durham Bank & Trust Company",historical_name="Durham Bank & Trust Co.",
             organization_type="bank and trust company",sector="finance_and_banking",city="Durham",state_or_region="North Carolina",
             country="United States",normalization_notes="Use the name in the 1939 and 1941 directories; no modern successor is substituted."),
        dict(key=P+"insurer",canonical_name="Home Security Life Insurance Company",historical_name="Home Security Life Insurance Co.",
             organization_type="life insurer",sector="finance_and_banking",city="Durham",state_or_region="North Carolina",country="United States"),
    ]
    people = [dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=IDENTITY,
                   name_variants=["George Watts Hill"],research_status="verified_employer_found",
                   manual_review_required=True,archival_review_priority="high",next_action=NEXT)]
    attempts = [dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",
                     query_text='Printed p. 208/15: "Watts Hill" and "George Watts Hill"; OSS, COI and Navy; 1939 and 1941 Durham city directories.',
                     query_variant_type="page208_precursor_agency_and_dated_corporate_roles",attempt_number=1,
                     started_at=DATE+"T21:48:00-05:00",completed_at=DATE+"T21:52:00-05:00",outcome="source_reviewed",
                     sources_reviewed=len(sources),research_notes="Earlier bank employment, an insurance board chair, Navy procurement, "
                     "and immediate COI affiliation are separate. Do not infer a practice of law, a prior naval commission, or the last civilian employer.",
                     next_action=NEXT,research_agent_version=VERSION)]

    claims,affiliations = [],[]

    def ref(k,kind="supports"):
        return dict(source_key=P+k,support_type=kind)

    def emit(key,org,as_found,role,relation,date,precision,basis,statement,timing,refs,quality,**where):
        link = P+key
        immediate = basis == "explicit_immediate"
        affiliations.append(dict(key=link,person_id=PERSON,organization_key=P+org,
                                 organization_name_as_found=as_found,role_title=role,relationship_type=relation,
                                 start_date=date,date_precision=precision,pre_oss_temporal_basis=basis,immediate_pre_oss=immediate,
                                 identity_confidence="high_confidence",claim_confidence="high",publication_status="published",
                                 source_quality=quality,research_notes=timing,**where))
        claims.append(dict(key=link+"-claim",person_id=PERSON,affiliation_key=link,
                           claim_type="immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
                           claim_text=statement,evidence_paraphrase=timing,identity_match_assessment=IDENTITY,
                           temporal_assessment=timing,source_quality=quality,claim_confidence="high",publication_status="published",
                           match_notes=IDENTITY,sources=[ref("index","context_only"),*refs]))

    emit("coi-assignment","coi","Office of the Coordinator of Information (COI)","Executive officer, Special Activities/Bruce",
         "government_assignment","1942-03","Joined COI in March 1942; June 13 agency reorganization, no individual end date",
         "explicit_immediate","Watts Hill served as a COI executive officer before the office became OSS in June 1942.",
         "Platt states his March COI appointment, specific office, and continued intelligence work after the June succession. "
         "The Roosevelt order establishes the institutional date, not the date of Hill's individual personnel action.",
         [ref("platt"),ref("state"),ref("order","context_only")],C)
    emit("navy-procurement","navy","Navy","Procurement work handling commission applications",
         "government_assignment",None,"Before March 1942; appointment terms and dates unknown","documented_prewar",
         "Rorin Platt reports that Watts Hill handled commission applications for the Navy before joining COI.",
         "The account places Navy procurement before the March 1942 COI appointment. It does not establish a naval commission, "
         "payroll status, or that the Navy was his immediately prior affiliation before OSS.",[ref("platt")],C)
    emit("bank-president","bank","Durham Bank & Trust Co.","President","employment","1939",
         "Recorded in 1939 and 1941 directories; tenure dates not asserted","documented_prewar",
         "The 1939 and 1941 Durham directories list Watts Hill as president of Durham Bank & Trust Co.",
         "Two dated business listings name the same president. These do not establish start or end of tenure, or identify his last civilian employer.",
         [ref("dir39"),ref("dir41"),ref("platt","context_only")],C,
         city="Durham",state_or_region="North Carolina",country="United States")
    emit("insurance-chair","insurer","Home Security Life Insurance Co.","Chairman of the board",
         "professional_affiliation","1941","Board role observed in the 1941 directory; terms unknown","documented_prewar",
         "The 1941 Durham directory identifies Watts Hill as board chairman of Home Security Life Insurance Co.",
         "The listing identifies a board position, not necessarily a salaried job. It does not establish employment terms or the last civilian employer.",
         [ref("dir41")],C,city="Durham",state_or_region="North Carolina",country="United States")
    return dict(bundle_version=VERSION,reviewer="Before OSS page 208 opening reviewer",sources=sources,organizations=orgs,
                person_updates=people,research_attempts=attempts,affiliations=affiliations,claims=claims)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
