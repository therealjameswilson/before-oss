"""Document Joseph Michel Jourden's earlier naval assignments and competing dates."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1147-jourden-navy-"
PID = "04d51084-2dd9-58b3-8a83-84d74195b086"
OUT = ROOT / "research/evidence-jourden-navy_batch-1147_2026-11-30.json"
MATCH = ("The unusual indexed Joseph M. Jourden and S/Lt grade agree with the memorial and Plan Sussex biography's Joseph Michel Jourden. "
         "A 1949 French service certificate recognizes the equivalent second-lieutenant grade for his joint wartime assignment, not a regular Navy commission. "
         "The French defense archive inventory GR 16 P 313032 and the Fondation de la France Libre name Joseph Michel; the Fondation also records Jean-Marie Stur. "
         "This is not the adjacent Almous G. Jourdan filing.")
CONFLICT = ("The national naval memorial and Plan Sussex biography put his decision to join Free France after the November 1942 North African landings. "
            "The Fondation de la France Libre tribute instead prints a July 25, 1942 FNFL engagement. On the surviving certificate, July 25, 1942 dates "
            "Decree 366, not his signature or an FNFL enlistment. This may explain the discrepancy, but does not settle it. The certificate validates separately "
            "dated French Resistance service starting in June 1944; it does not establish his personal OSS intake date.")
NEXT = ("Read the Box 384 intake, French Service historique de la Défense folder GR 16 P 313032 and the dated naval service roll. "
        "Locate the signed FNFL engagement and BCRA appointment before assigning an immediate pre-OSS role. No civilian employment is established.")


def ref(key, **options):
    return dict(source_key=P+key, **options)


def build():
    index = dict(official()[0],key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Box 384",
                 locator="Printed p. 237, row 31; Joseph M. Jourden, S/Lt")
    documents = [
        index,
        dict(source(P+"naval","https://memorial-national-des-marins.fr/j/6950-jourden-joseph-michel",
                    "Jourden Joseph Michel","Association Aux Marins","Mémorial national des marins morts pour la France",None,
                    "Biographical paragraphs on naval service in Brest, the Condorcet assignment, and the sequence leading to OSS-related work",B),access_date=DATE),
        dict(source(P+"sussex","https://www.plan-sussex-1944.net/en/biographies/jourden_joseph.htm",
                    "Joseph Michel Jourden","Plan Sussex historical project","Plan Sussex 1943–1944",None,
                    "Biography and Military Pathway; full name, wartime rank, former French Navy service, and period chronology",C),access_date=DATE),
        dict(source(P+"foundation","https://francelibre.net/site/wp-content/uploads/2025/06/250625Brochure_LeConquet_Molene.pdf#page=61",
                    "Hommage aux Forces Françaises Libres: Le Conquet et Molène","Fondation de la France Libre",
                    "Fondation de la France Libre","2025",
                    "PDF images 61 and 74, Joseph Jourden, alias Jean-Marie Stur; dates and Navy/FNFL affiliations",B),access_date=DATE),
        dict(source(P+"certificate","https://www.plan-sussex-1944.net/en/biographies/pdf/jourden_attestation_appartenance_FFC.pdf",
                    "Attestation d’appartenance aux F.F.C. — Joseph Jourden",
                    "French Secrétariat d’État aux Forces armées (Guerre), Direction du personnel militaire, 6e bureau",
                    "Plan Sussex 1943–1944 (facsimile of French government certificate)","1949-11-23",
                    "PDF p. 1, contract statement citing Decree 366, credited service, and homologated grade",A),access_date=DATE,
             archival_identifier="Attestation n° 81000"),
        dict(source(P+"decree","https://www.defense.gouv.fr/chemins-memoire/histoire-memoires/ressources-historiques/seconde-guerre-mondiale/resister/france-libre/decret-366",
                    "Le décret 366 du 25 juillet 1942","Ministère des Armées et des Anciens combattants",
                    "Ministère des Armées et des Anciens combattants",None,
                    "Description of the decree dated July 25, 1942 and French Resistance homologation",A),access_date=DATE),
        dict(source(P+"shd","https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_J.pdf",
                    "Dossiers administratifs de résistantes et résistants — Lettre J",
                    "Service historique de la Défense","Musée de la Résistance en ligne (archival finding aid)",None,
                    "Entry GR 16 P 313032, Joseph Michel Jourden; FFC status, not an FNFL enlistment date",A),access_date=DATE,
             archival_identifier="SHD GR 16 P 313032"),
    ]
    orgs = [
        dict(key=P+"french-navy",organization_id="dfa80bf9-ae5a-5d14-a3dd-6a6aa87fa192",canonical_name="French Navy",
             historical_name="Marine nationale",aliases=["Marine nationale française","French naval service"],
             organization_type="naval service",sector="military",country="France",
             normalization_notes="This broad naval-service entity preserves Ancergues's documented pre-BCRA pathway without silently merging individual ships, schools, squadrons, or the BCRA."),
        dict(key=P+"fnfl",canonical_name="Free French Naval Forces",historical_name="Forces navales françaises libres",
             aliases=["FNFL","Forces Navales Françaises Libres"],organization_type="wartime naval forces",sector="military",country="France",
             normalization_notes="Separate wartime Free French institution; not merged with either the broad French Navy entity or the BCRA."),
    ]
    affiliations,claims=[],[]
    for tag,org,printed,role,date,precision,city,conf,temporal,paraphrase,timing,refs in (
        ("brest","french-navy","Marine","Navy sailor in communications","1940","Service documented in 1940; entry date unknown","Brest","high","documented_prewar",
         "The naval memorial places Jourden in French Navy service in Brest in 1940, working in naval communications.",
         "The account identifies a dated 1940 assignment before OSS existed. It does not say when he first joined the Navy or name a prior civilian employer.",
         [ref("naval"),ref("sussex"),ref("foundation",support_type="context_only")]),
        ("condorcet","french-navy","Marine, Condorcet","Naval posting aboard Condorcet","1941","Rejoined in 1941; reporting and departure dates unknown","Toulon","high","documented_prewar",
         "Jourden returned to French Navy service in 1941 and was assigned to the Condorcet at Toulon.",
         "The start sequence predates OSS. The source does not give a precise onboard start or end or establish the ship as Jourden's immediate pre-OSS posting.",
         [ref("naval"),ref("sussex"),ref("foundation",support_type="context_only")]),
        ("free-french","fnfl","Forces navales françaises libres","Free French naval service (reported)",None,
         "Reports disagree on the 1942 engagement chronology; no date adopted",None,"medium","temporal_relation_uncertain",
         "The Fondation de la France Libre attributes Free French Naval Forces service to Jourden before the joint assignment; the exact timing is not resolved.",
         CONFLICT,[ref("foundation"),ref("naval",support_type="context_only"),ref("sussex",support_type="context_only"),
                   ref("certificate",support_type="context_only"),ref("decree",support_type="context_only")]),
    ):
        key=P+tag
        visibility="published" if conf=="high" else "publish_qualified"
        affiliations.append(dict(key=key,person_id=PID,organization_key=P+org,organization_name_as_found=printed,
                                 role_title=role,relationship_type="military_assignment",start_date=date,date_precision=precision,
                                 city=city,country="France" if city else None,pre_oss_temporal_basis=temporal,identity_confidence="high_confidence",
                                 claim_confidence=conf,source_quality=B,publication_status=visibility,research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=PID,affiliation_key=key,claim_type="other_pre_oss_affiliation",
                           claim_text=paraphrase,evidence_paraphrase=paraphrase,identity_match_assessment=MATCH,
                           temporal_assessment=timing,match_notes=MATCH,claim_confidence=conf,source_quality=B,publication_status=visibility,
                           sources=[ref("index",support_type="context_only"),ref("shd",support_type="context_only"),*refs]))
    return dict(bundle_version=P+"v1",reviewer="Before OSS French naval chronology reviewer",sources=documents,organizations=orgs,
                affiliations=affiliations,claims=claims,
                person_updates=[dict(person_id=PID,identity_status="high_confidence",identity_evidence=MATCH,
                                     name_variants=["Joseph Michel Jourden","Jean-Marie Stur"],
                                     personnel_category="foreign_or_allied_military_personnel",allied_or_foreign_personnel=True,
                                     research_status="needs_temporal_review",manual_review_required=True,
                                     archival_review_priority="high",next_action=NEXT)],
                research_attempts=[dict(key=P+"follow-up",person_id=PID,source_adapter="manual_primary_source_review",
                                        attempt_number=16,started_at=DATE+"T08:49:00-05:00",completed_at=DATE+"T08:59:00-05:00",
                                        query_text="Joseph M Jourden, Joseph Michel Jourden, S/Lt Jourden and Jean-Marie Stur; naval memorial, Plan Sussex biography and FFC certificate image, Fondation de la France Libre, French defense decree guidance and finding aid, and OSS index.",
                                        query_variant_type="allied_service_chronology",outcome="source_reviewed",sources_reviewed=7,
                                        research_notes="The French sources identify earlier naval service at Brest and on Condorcet; the Free French Naval Forces and Algiers chronology needs original-service review. "+CONFLICT,
                                        rejection_reasons="Captivity and activities recorded during captivity are not civilian employment. No family's work, joint-plan training date, or unsupported earlier position is assigned.",
                                        next_action=NEXT,research_agent_version=P+"v1")])


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
