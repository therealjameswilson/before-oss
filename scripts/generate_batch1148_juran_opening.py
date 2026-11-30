"""Record Nathan H. Juran's studio employment and qualified wartime transition."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1148-juran-"
PID = "b3bfe8c8-c629-57d5-9dc3-16d2b5dd6e47"
OUT = ROOT / "research/evidence-nathan-h-juran_batch-1148_2026-11-30.json"
MATCH = ("The unusual printed Nathan H. Juran matches the inventor name in U.S. patent 2,410,447, which identifies him with the Navy in wartime. "
         "The AFI authority expands H. to Hertz; the Directors Guild and two separately authored obituaries connect this exact film career to wartime OSS. "
         "The 1945 Navy register text did not establish a match, so the indexed six-digit field and Lt have not been validated as a specific naval appointment.")
NEXT = ("Read Box 386 and original Navy accession or appointment orders to establish commission, branch subcategory and exact OSS posting dates. "
        "Check studio payroll records for dates, including the last day at Fox. Do not synthesize dates from release credits.")


def ref(tag, **extra):
    return dict(source_key=P+tag, **extra)


def build():
    index=dict(official()[0],key=P+"index",archival_identifier="RG 226, Entry A1-224, Box 386",
               locator="Printed p. 238/18, Nathan H. Juran, Lt")
    sources=[
        index,
        source(P+"afi","https://catalog.afi.com/Film/26746-HOW-GREEN-WAS-MY-VALLEY",
               "How Green Was My Valley (1941)","AFI Catalog editors","American Film Institute",None,
               "Production company, art-director credit, and June to early August 1941 production dates",B),
        source(P+"person","https://catalog.afi.com/Person/116399-Nathan-Hertz-Juran-?isMiscCredit=False",
               "Nathan Hertz Juran","AFI Catalog editors","American Film Institute",None,
               "Authority name and art direction credits, including 1941 and 1942 projects",B),
        source(P+"oscars","https://www.oscars.org/oscars/ceremonies/1942",
               "The 14th Academy Awards","Academy of Motion Picture Arts and Sciences",
               "Academy of Motion Picture Arts and Sciences","1942","Black-and-white art direction award, Nathan Juran",B),
        source(P+"lat","https://www.latimes.com/archives/la-xpm-2002-nov-01-me-juran1-story.html",
               "Nathan Juran, 95; Art Director, Filmmaker","Dennis McLellan","Los Angeles Times","2002-11-01",
               "Career paragraphs about architectural work, RKO, Twentieth Century-Fox, and Navy-to-OSS sequence",C),
        source(P+"guardian","https://www.theguardian.com/news/2002/nov/11/guardianobituaries.filmnews",
               "Nathan Juran","Ronald Bergan","The Guardian","2002-11-11",
               "Prewar architecture, RKO drafting, Fox art direction and wartime U.S. Navy/OSS summary",C),
        source(P+"dga","https://www.dga.org/Craft/VisualHistory/Interviews/Nathan-Juran",
               "Nathan Juran — Visual History","John Landis; Directors Guild of America",
               "Directors Guild of America",None,"Public biographical summary of architectural career and later OSS service",B),
        dict(source(P+"patent","https://patents.google.com/patent/US2410447A/en",
                    "U.S. patent 2,410,447","United States Patent Office; Nathan H. Juran",
                    "United States Patent Office, scan indexed by Google Patents","1946-11-05",
                    "Bibliographic description, name and Navy affiliation; application dated October 30, 1944",A),
             archival_identifier="US 2,410,447"),
    ]
    orgs=[
        dict(key=P+"fox",organization_id="c1d4bd1d-696c-53d8-85e4-fb30e7ef58bf",
             canonical_name="Twentieth Century-Fox Film Corporation",historical_name="20th Century Fox Studios",
             organization_type="film studio",sector="arts_and_culture",city="Los Angeles",state_or_region="California",country="United States",
             aliases=["20th Century Fox Studios","20th Century-Fox"],
             normalization_notes="The historical studio name is retained; no modern successor name is substituted."),
        dict(key=P+"rko",organization_id="4d80c49f-2208-5c9e-8a25-c8da9544197e",canonical_name="RKO",historical_name="RKO",
             organization_type="motion picture studio",sector="arts_and_culture",city="Los Angeles",state_or_region="California",country="United States",
             aliases=[],normalization_notes="The near-contemporary source gives only RKO. The project does not silently substitute a more specific corporate entity."),
        dict(key=P+"navy",organization_id="72039334-3be1-5674-b788-41418310030a",canonical_name="United States Navy",historical_name="U.S. Navy",
             organization_type="military branch",sector="military",country="United States",aliases=["U.S. Navy"],
             normalization_notes="Military service is separate from civilian employment."),
    ]
    affiliations,claims=[],[]
    for tag,label,role,rel,date,confidence,quality,basis,statement,timing,refs in (
        ("fox","Twentieth Century-Fox Film Corp.","Art director","employment","1941","high",B,"documented_prewar",
         "Juran worked as an art director for Twentieth Century-Fox by 1941. It is the most recent civilian employer documented here before his Navy service.",
         "AFI and the Academy confirm the work; the obituaries connect the studio career to his naval entry. The dates on films are not payroll dates, "
         "and the reviewed sources do not give his last day on the Fox payroll. Fox is not an immediate OSS assignment.",
         [ref("afi"),ref("oscars"),ref("lat"),ref("guardian")]),
        ("rko","RKO","Art department draftsman","employment",None,"high",C,"documented_prewar",
         "The two obituaries describe Juran working in the RKO art department as a draftsman before he moved to Twentieth Century-Fox.",
         "Both sources place RKO before the documented 1941 Fox work. The dates and the exact payroll entity behind the reported RKO studio name are unknown.",
         [ref("lat"),ref("guardian"),ref("afi",support_type="context_only")]),
        ("navy","United States Navy","Naval service before the OSS assignment (reported)","military_assignment",None,"medium",C,"probable_immediate",
         "The Los Angeles Times reports that Juran entered the Navy and was assigned to OSS. His wartime Navy affiliation is independently documented.",
         "The newspaper dates neither Navy entry nor the OSS transfer. The October 1944 patent application independently documents Navy status "
         "by that date, but does not date the transfer or rule out intervening duty. The precise grade and original unit are unresolved.",
         [ref("lat"),ref("guardian"),ref("patent",support_type="context_only"),ref("dga",support_type="context_only")]),
    ):
        key=P+tag
        status="published" if confidence=="high" else "publish_qualified"
        affiliations.append(dict(key=key,person_id=PID,organization_key=key,organization_name_as_found=label,
                                 role_title=role,relationship_type=rel,start_date=date,
                                 date_precision="Documented by 1941, not start date" if date else "Sequence only; dates not established",
                                 city="Los Angeles" if rel=="employment" else None,state_or_region="California" if rel=="employment" else None,
                                 country="United States",immediate_pre_oss=tag=="navy",last_civilian_pre_service=tag=="fox",
                                 pre_oss_temporal_basis=basis,identity_confidence="high_confidence",claim_confidence=confidence,
                                 source_quality=quality,publication_status=status,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key,
                           claim_type={"fox":"last_civilian_pre_service","rko":"other_pre_oss_affiliation","navy":"immediate_pre_oss_affiliation"}[tag],
                           claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=MATCH,
                           temporal_assessment=timing,match_notes=MATCH,claim_confidence=confidence,source_quality=quality,publication_status=status,
                           sources=[ref("index",support_type="context_only"),ref("person",support_type="context_only"),*refs]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS film and service chronology reviewer",sources=[dict(s,access_date=DATE) for s in sources],
                organizations=orgs,affiliations=affiliations,claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     name_variants=["Nathan Hertz Juran","Nathan Jerry Juran"],
                                     personnel_category="unknown_or_indeterminate",commissioned_officer=None,
                                     research_status="verified_employer_found",manual_review_required=True,
                                     archival_review_priority="medium",next_action=NEXT)],
                research_attempts=[dict(key=P+"initial-review",person_id=PID,source_adapter="manual_primary_source_review",
                                        attempt_number=1,started_at=DATE+"T09:20:00-05:00",completed_at=DATE+"T09:24:00-05:00",
                                        query_text="Nathan H. Juran, Nathan Hertz Juran, Nathan Juran; OSS, Navy register, patent, film credits, RKO, Twentieth Century-Fox, wartime film and labor history.",
                                        query_variant_type="film_employment_and_navy_sequence",outcome="source_reviewed",sources_reviewed=9,
                                        research_notes=MATCH+" Fox is the most recent documented civilian role; Navy is a qualified separate pathway.",
                                        rejection_reasons="Do not treat the Naval Reserve as established, infer a branch from the Lt abbreviation, or equate film release dates with employment dates. No education is labeled employment.",
                                        next_action=NEXT,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
