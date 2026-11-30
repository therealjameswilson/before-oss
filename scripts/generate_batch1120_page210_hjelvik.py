"""Replay Birger Hjelvik's page 210 opening review and Army crosswalk decision."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import C, DATE

P = "b1120-p210-hjelvik-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page210-birger-hjelvik_batch-1120_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1120_page210_hjelvik.csv"
PERSON = "8ccb85cc-601c-504b-b4cd-0b896edc6663"
CANDIDATE = "13a84af6-e0ad-5045-99b0-5d8853790246"
IDENTITY = ("Birger I. Hjelvik and the nonshared protected field agree between index and Army entry. "
            "The published wartime roster reproduces the protected field with the given-name spelling Berger; "
            "Birger remains the indexed spelling.")
NOTE = ("The Army entry's code identifies the unskilled tier of lumbering, rafting, and woodcutting. "
        "It is not a specific job title, named employer, location, or proof of the date of first OSS service.")
NEXT = "Review Box 337 for the dated OSS appointment, original Army unit, and a named civilian employer."


def build():
    sources=[dict(s,key=P+k,access_date=DATE) for s,k in zip(official(),("index","army","tech","codes"),strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Box 337",locator="Printed p. 210/1; Birger I. Hjelvik, T-5")
    sources[1]["locator"]="ASNEF.FIN.DAT; protected comparison, September 9, 1942 entry"
    sources[3]["locator"]="Physical p. 173, skill key and 4, 6, 8-30"
    sources.append(dict(source(P+"bolland","https://www.casematepublishers.com/9781636241210/among-the-firsts-lieutenant-colonel-gerhard-l-bollands-unconventional-war/",
                               "Among the Firsts: Lieutenant Colonel Gerhard L. Bolland’s Unconventional War","Matthew T. Bolland",
                               "Casemate Publishers","2022","ISBN 9781636241210; wartime roster, Pfc. Berger I. Hjelvik",C),
                        archival_identifier="ISBN 9781636241210; roster line for Pfc. Berger I. Hjelvik",access_date=DATE))
    refs=[dict(source_key=P+k,support_type="supports" if k in {"army","codes","bolland"} else "context_only")
          for k in ("index","army","tech","codes","bolland")]
    link=P+"occupation"
    return dict(bundle_version=VERSION,reviewer="Before OSS page 210 archival reviewer",sources=sources,
                person_updates=[dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=IDENTITY,
                                     name_variants=["Berger I. Hjelvik"],personnel_category="enlisted_army_personnel",
                                     commissioned_officer=False,research_status="occupation_only_found",next_action=NEXT,
                                     manual_review_required=True,archival_review_priority="medium")],
                research_attempts=[dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",
                                        query_text='Printed p. 210/1: "Birger I. Hjelvik", "Berger I. Hjelvik"; protected Army crosswalk, period occupation book, dated earlier work and wartime roster.',
                                        query_variant_type="page210_army_occupation_and_name_variant",attempt_number=1,
                                        started_at=DATE+"T22:41:03-05:00",completed_at=DATE+"T22:42:34-05:00",
                                        outcome="source_reviewed",sources_reviewed=len(sources),research_notes=NOTE,
                                        next_action=NEXT,research_agent_version=VERSION)],
                affiliations=[dict(key=link,person_id=PERSON,role_title="Unskilled lumbering, rafting, or woodcutting work",
                                   occupation="Unskilled lumbering, rafting, or woodcutting work",relationship_type="unknown",
                                   start_date="1942-09-09",end_date="1942-09-09",
                                   date_precision="Single dated Army-entry observation only",
                                   pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence="high_confidence",
                                   source_quality=A,claim_confidence="high",publication_status="publish_qualified",research_notes=NOTE)],
                claims=[dict(key=P+"occupation-claim",affiliation_key=link,person_id=PERSON,claim_type="occupation",
                             claim_text="The Army entry dated September 9, 1942 records the civilian category: unskilled lumbering, rafting, or woodcutting work.",
                             evidence_paraphrase=NOTE,identity_match_assessment=IDENTITY,
                             temporal_assessment="Single observation at Army entry; it does not establish the sequence relative to first OSS appointment.",
                             source_quality=A,claim_confidence="high",publication_status="publish_qualified",
                             match_notes=IDENTITY,sources=refs)])


if __name__=="__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",CANDIDATE,"accepted",IDENTITY+" "+NOTE,bundle["reviewer"],VERSION))
