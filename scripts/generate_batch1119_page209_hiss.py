"""Replay the first page 209 career review without conflating publishers and employers."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1114_page204_opening import B, DATE

P = "b1119-p209-hiss-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page209-philip-hiss_batch-1119_2026-11-29.json"
PERSON = "208e0f08-363c-5e6c-b920-d568d661457d"
IDENTITY = ("The uncommon Philip H. Hiss index name agrees with the archival name Philip Hanson Hiss. "
            "The university's collection description explicitly links this photographer and author to wartime OSS service; "
            "the museum library independently attests the full author name.")
NEXT = ("Review Box 336 for appointment dates, rank and any documented employer or preceding assignment. "
        "The publisher and repositories are not evidence of payroll.")
NOTE = ("The dated book and photograph collection establish authored and photographic work before OSS existed. "
        "They do not establish a staff employer, full-time occupation, compensation or the last job before wartime service.")


def build():
    index,*_ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,
             archival_identifier="RG 226, Entry A1-224, Box 336",locator="Printed p. 209/32, Hiss / Philip / H"),
        dict(source(P+"ucsb","https://www.library.ucsb.edu/special-collections/collections/bernath",
                    "Stuart L. Bernath Diplomatic History and International Studies Collection",None,
                    "University of California, Santa Barbara Library Special Research Collections",None,
                    "Bernath Mss 76, Philip Hanson Hiss Photograph Collection, 1939–early 1940s",B),access_date=DATE),
        dict(source(P+"bali",None,"Bali","Philip Hanson Hiss","Smithsonian Libraries and Archives",
                    "1941","Smithsonian Libraries, DS647.B2H52X 1941; authorship, not a publisher employment record",B),
             archival_identifier="Smithsonian Libraries, DS647.B2H52X 1941",access_date=DATE),
    ]
    people = [dict(person_id=PERSON,identity_status="high_confidence",identity_evidence=IDENTITY,
                   name_variants=["Philip Hanson Hiss"],research_status="occupation_only_found",
                   manual_review_required=True,archival_review_priority="medium",next_action=NEXT)]
    attempts = [dict(key=P+"attempt",person_id=PERSON,source_adapter="manual_primary_source_review",
                     query_text='Printed p. 209/32: "Philip H. Hiss" and "Philip Hanson Hiss"; wartime OSS, Bernath Mss 76, Smithsonian 1941 Bali catalog record.',
                     query_variant_type="page209_dated_author_and_photographer",attempt_number=1,
                     started_at=DATE+"T22:18:00-05:00",completed_at=DATE+"T22:21:35-05:00",outcome="source_reviewed",
                     sources_reviewed=len(sources),research_notes=NOTE,next_action=NEXT,research_agent_version=VERSION)]
    affs,claims = [],[]
    for k,title,year,precision,statement,basis,refs in (
        ("book","Author","1941","Publication year; drafting interval unknown",
         "Philip Hanson Hiss was the author of Bali, published in 1941.",
         "The dated book predates OSS; a publisher's imprint is not evidence of employment.",
         [("index","context_only"),("ucsb","supports"),("bali","supports")]),
        ("photos","Photographer","1939","Approximate earliest dates in collection; end of activity not asserted",
         "The University of California, Santa Barbara holds professional photographs taken by Philip Hanson Hiss from about 1939 into the early 1940s.",
         "The subject and approximate earliest date are documented; no institution or client hired him on the evidence reviewed.",
         [("index","context_only"),("ucsb","supports")]),
    ):
        link=P+k
        affs.append(dict(key=link,person_id=PERSON,role_title=title,occupation=title,relationship_type="unknown",
                         start_date=year,date_precision=precision,pre_oss_temporal_basis="documented_prewar",
                         identity_confidence="high_confidence",claim_confidence="high",source_quality=B,publication_status="published",
                         research_notes=basis))
        claims.append(dict(key=link+"-claim",affiliation_key=link,person_id=PERSON,claim_type="occupation",
                           claim_text=statement,evidence_paraphrase=basis,identity_match_assessment=IDENTITY,
                           temporal_assessment=basis,source_quality=B,claim_confidence="high",publication_status="published",
                           match_notes=IDENTITY,sources=[dict(source_key=P+src,support_type=how) for src,how in refs]))
    return dict(bundle_version=VERSION,reviewer="Before OSS page 209 archival reviewer",sources=sources,
                person_updates=people,research_attempts=attempts,affiliations=affs,claims=claims)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
