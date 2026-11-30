"""Save three page 216 reviews with evidence-limited conclusions."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

DATE = "2026-11-30"
P = "b1126-p216-opening-"
VERSION = P + "v1"
REVIEWER = "Before OSS page 216 opening reviewer"
OUTPUT = ROOT / "research/evidence-page216-opening_batch-1126_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1126_page216_opening.csv"
HOPPIN = "002f9c5d-9208-5d67-ae1f-10fb13928865"
HOPSEKER = "80005a42-3bab-511a-a10b-626edd322fcc"
HORNEFFER = "7b65ba89-761e-54d8-98a2-be82919200ac"
EXACT_CANDIDATE = "fdc060f2-be2d-5c74-ba9a-03271ea66e3b"

HOPPIN_ID = ("A 1944 OSS mission memo signed by Army Lt. Col. Frederic G. Hoppin corroborates the distinctive "
             "indexed name. The 1946 trade notice connects the same full name and wartime Army rank to the brokerage.")
HOPPIN_TIME = ("The notice says Hoppin resumed an active partnership after Army discharge. This supports an earlier "
               "association, while the 1940 directory dates the firm, not his personal tenure. The precise start date, "
               "employment terms and immediate pre-OSS chronology are not established.")
HORNEFFER_ID = ("The North African theater interview index gives the distinctive full name, middle initial, "
                "second-lieutenant grade and Algiers posting for the Box 348 indexed name.")
HORNEFFER_TIME = ("This roster locates a wartime interview; it does not establish when he entered OSS "
                  "or give an earlier occupation or employer.")


def build():
    index, army, _, codes = official()
    mats = (
        ("hoppin-memo","https://www.elia.org.gr/userfiles/pdf_archieve/1944%2012-3144%20OSS%2C%20Caiques%2C%20Irini%2C%20Reese%2C%20ISLD%2C%20%5B39%20pgs%5D%20226-210-WN10543%20%28Admin%29.pdf",
         "OSS Middle East mission correspondence on loss of the Irini","Office of Strategic Services",
         "Hellenic Literary and Historical Archive (ELIA/MIET)","1944-07-18",
         "RG 226, WN10543, July 18 memorandum; Hoppin's signature and mission title",A,"226-210-WN10543"),
        ("hoppin-trade","https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19460321_section2.pdf",
         "Commercial & Financial Chronicle, March 21, 1946","Commercial & Financial Chronicle",
         "Federal Reserve Bank of St. Louis, FRASER","1946-03-21",
         "Printed p. 1556 (PDF p. 16), left column; prior partnership resumed; original scan read",C,None),
        ("hoppin-directory","https://fraser.stlouisfed.org/title/rand-mcnally-bankers-directory-105/final-1940-edition-598433/content/fulltext/rmbd_1940final_11_investmentbankersassociationofamerica",
         "Rand McNally Bankers Directory, final 1940 edition","Rand McNally",
         "Federal Reserve Bank of St. Louis, FRASER","1940",
         "New York stock exchange firms, Hoppin Bros. & Co.; firm name corroboration only",C,None),
        ("horneffer-roster","https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full",
         "Index of Personnel Interviewed in the North African Theater of Operations","Office of Strategic Services",
         "Hoover Institution Library & Archives",None,
         "Entry 260, Michel G. Horneffer; references interview p. 9, section XXXII",A,"HIA-GOODFELLOW-4-A-9-10-7"),
    )
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 348",
             locator="Printed p. 216/2, /3 and /20; protected entries withheld"),
        dict(army,key=P+"army",access_date=DATE,locator="ASNEF.FIN.DAT, entry of Nov. 17, 1942; protected value omitted"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 173; category 4-75, machinists, skilled-level key"),
    ]
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE,document_number=dn)
                   for k,u,t,a,r,d,l,q,dn in mats)
    people, attempts = [], []
    for row,pid,name,kind,status,note,step,refs in (
        (2,HOPPIN,"Frederic G. Hoppin","high_confidence","needs_temporal_review",HOPPIN_ID+" "+HOPPIN_TIME,
         "Find a contemporaneous partnership or transfer record before labeling a last civilian role.",
         ("index","hoppin-memo","hoppin-trade","hoppin-directory")),
        (3,HOPSEKER,"Eri W. Hopseker","high_confidence","occupation_only_found",EXACT+" "+OBSERVATION,
         "Find a named employer and appointment date; do not substitute later teaching for pre-OSS work.",
         ("index","army","codes")),
        (20,HORNEFFER,"Michel G. Horneffer","high_confidence","requires_archival_review",HORNEFFER_ID+" "+HORNEFFER_TIME,
         "Obtain the original interview at p. 9, section XXXII, and Box 348 assignment records.",
         ("index","horneffer-roster")),
    ):
        action = "Review Box 348. "+step
        people.append(dict(person_id=pid,identity_status=kind,identity_evidence=note,research_status=status,
                           manual_review_required=True,next_action=action,archival_review_priority="medium"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 216/{row}: "{name}"; OSS and earlier work searches; reviewed {", ".join(refs)}.',
                             query_variant_type="page216_documentary_and_army_opening",attempt_number=1,
                             started_at=DATE+"T01:03:14-05:00",completed_at=DATE+"T01:09:20-05:00",
                             outcome="source_reviewed",sources_reviewed=len(refs),research_notes=note,next_action=action,
                             research_agent_version=VERSION))
    firm = dict(key=P+"firm",canonical_name="Hoppin Bros. & Co.",historical_name="Hoppin Bros. & Co.",
                aliases=["Frederic G. Hoppin Bros. & Co."],organization_type="stock brokerage",
                sector="finance_and_banking",city="New York",state_or_region="New York",country="United States",
                normalization_notes="The trade notice variant agrees with the separately listed exchange firm's business location.")
    aff = [
        dict(key=P+"partnership",person_id=HOPPIN,organization_key=firm["key"],
             organization_name_as_found="Frederic G. Hoppin Bros. & Co.",role_title="Active brokerage partner",
             relationship_type="professional_affiliation",date_precision="Earlier association implied by resumption; no exact dates",
             pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence="high_confidence",
             publication_status="publish_qualified",claim_confidence="high",source_quality=C,research_notes=HOPPIN_TIME),
        dict(key=P+"machinist",person_id=HOPSEKER,role_title="Skilled machinist",occupation="Skilled machinist",
             relationship_type="unknown",start_date="1942-11-17",end_date="1942-11-17",
             date_precision="One dated Army-entry observation only",pre_oss_temporal_basis="temporal_relation_uncertain",
             identity_confidence="high_confidence",publication_status="publish_qualified",claim_confidence="high",
             source_quality=A,research_notes=OBSERVATION),
    ]

    def cite(*pairs):
        return [dict(source_key=P+k,support_type="supports" if support else "context_only") for k,support in pairs]

    claims = [
        dict(key=P+"partnership-claim",affiliation_key=P+"partnership",person_id=HOPPIN,
             claim_type="other_pre_oss_affiliation",
             claim_text="After Army service, Frederic G. Hoppin resumed his active partnership with Hoppin Bros. & Co.",
             evidence_paraphrase=HOPPIN_TIME,identity_match_assessment=HOPPIN_ID,temporal_assessment=HOPPIN_TIME,
             source_quality=C,claim_confidence="high",publication_status="publish_qualified",match_notes=HOPPIN_ID,
             sources=cite(("hoppin-trade",True),("hoppin-memo",False),("hoppin-directory",False),("index",False))),
        dict(key=P+"machinist-claim",affiliation_key=P+"machinist",person_id=HOPSEKER,
             claim_type="occupation",claim_text="The Army entry dated November 17, 1942 records the skilled machinist category.",
             evidence_paraphrase=OBSERVATION,identity_match_assessment=EXACT,temporal_assessment=OBSERVATION,
             source_quality=A,claim_confidence="high",publication_status="publish_qualified",match_notes=EXACT,
             sources=cite(("army",True),("codes",True),("index",False))),
        dict(key=P+"horneffer-identity",person_id=HORNEFFER,claim_type="identity",
             claim_text="The North African theater interview index identifies Michel G. Horneffer as a second lieutenant in Algiers.",
             evidence_paraphrase=HORNEFFER_TIME,identity_match_assessment=HORNEFFER_ID,temporal_assessment=HORNEFFER_TIME,
             source_quality=A,claim_confidence="high",publication_status="published",match_notes=HORNEFFER_ID,
             sources=cite(("horneffer-roster",True),("index",False))),
    ]
    return dict(bundle_version=VERSION,reviewer=REVIEWER,sources=sources,organizations=[firm],person_updates=people,
                research_attempts=attempts,affiliations=aff,claims=claims)


if __name__=="__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",EXACT_CANDIDATE,"accepted",EXACT+" "+OBSERVATION,REVIEWER,VERSION))
