"""Build the first reviewed page 253 evidence for Erasmus Kloman and François Klotz."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE
from scripts.generate_batch1160_page250_documentary import supplied_organization

P = "b1163-p253-opening-"
OUT = ROOT / "research/evidence-page253-opening_batch-1163_2026-11-30.json"
REVIEWER = "Before OSS evidence review: Kloman’s artillery training and Klotz’s French chronology"
CIA = "https://www.cia.gov/resources/csi/static/Intel-Officers-Bookshelf-50.1.pdf#page=17"
PAW = "https://paw.princeton.edu/sites/default/files/pdf/04252018_issue.pdf#page=43"
NPS = "https://www.nps.gov/articles/summary-and-conclusion.htm"
BOOK = "https://books.google.com/books?hl=en&id=gBRnAAAAMAAJ"
SHD = "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_K.pdf#page=106"
KLOTZ = "https://fnapog.fr/le-lieutenant-francois-klotz-resistant/"


def build(db, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    idx,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=253",
             archival_identifier="RG 226, Entry A1-224, Box 411",locator="Printed p. 253, rows 11 and 16"),
        source(P+"cia",CIA,"The Intelligence Officer’s Bookshelf: review of Assignment Algiers",
               "Hayden B. Peake","Center for the Study of Intelligence, Central Intelligence Agency","2006-03",
               "PDF image 17, opening review paragraph: artillery training and selection in November 1943",B),
        source(P+"paw",PAW,"Princeton Alumni Weekly, April 25, 2018",None,"Princeton Alumni Weekly","2018-04-25",
               "Printed p. 56, PDF image 43, Erasmus H. Kloman ’43 memorial",B),
        source(P+"nps",NPS,"Summary and Conclusion: OSS Training in the National Parks and Service Abroad in World War II",
               "John Whiteclay Chambers II","National Park Service",None,
               "Note 15 and corresponding text: Erasmus Kloman entered OSS as a Princeton graduate and lieutenant",B),
        source(P+"book",BOOK,"Assignment Algiers: With the OSS in the Mediterranean Theater","Erasmus H. Kloman",
               "Naval Institute Press","2005","Book description: Army training at Fort Bragg, initial interview in 1943",B),
        dict(source(P+"shd",SHD,"Service historique de la Défense, index des dossiers individuels de résistants (K)",
                    "Service historique de la Défense","Musée de la Résistance en ligne",None,
                    "PDF image 106, François Klotz, GR 16 P 321082, Garches, 1908",A),
             archival_identifier="SHD GR 16 P 321082"),
        source(P+"fn",KLOTZ,"Le Lieutenant François KLOTZ : Résistant",None,
               "Fédération Nationale Autonome des Pupilles de la Nation et Orphelins de Guerre",None,
               "Opening family account and separately reproduced biographical notice; perfume industry, unit chronology, January versus February 1944",C),
    ]
    orgs=[
        dict(supplied_organization(db,"army","04d90237-ae57-55c9-91fc-00744f8d6170","United States Army Field Artillery"),key=P+"army"),
        dict(supplied_organization(db,"princeton","796106dc-8d9b-508a-a11b-ed5884e89f68","Princeton University"),key=P+"princeton"),
        dict(key=P+"193",canonical_name="193e régiment d’artillerie",historical_name="193e régiment d’artillerie",
             aliases=["193e régiment d'artillerie"],organization_type="French Army regiment",sector="military",
             country="France",normalization_notes="Regiment named in the biographical notice for the 1939–40 mobilization."),
        dict(key=P+"spahi",canonical_name="1er régiment de spahis marocains",historical_name="1er régiment de spahis marocains",
             organization_type="French Army regiment",sector="military",
             normalization_notes="The notice associates this regiment with the 2e DB; no modern unit identification inferred."),
    ]
    claims,affiliations,updates,attempts=[],[],[],[]
    for r,pid,expected in (
        (11,"a3abdc83-ee3f-59b9-832e-8d487a54d024","Erasmus Kloman"),
        (16,"18e32a16-352e-5425-9567-9b5694d804a3","Francois Klotz"),
    ):
        row=db.execute("""
            SELECT p.person_id,p.display_name,p.research_status,p.research_attempt_number,s.box_number
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=253 AND s.source_row_number=?
        """,(r,)).fetchone()
        if row != (pid,expected,"not_started",0,411):
            raise ValueError(f"Unexpected initial row {r}.")
        if r==11:
            identity=("The uncommon indexed name and officer grade agree with Kloman’s authored memoir and the NPS account of his OSS "
                      "service as an officer. Princeton’s memorial confirms the middle initial, class and Mediterranean OSS connection.")
            action="Box 411: confirm initial Army assignment and OSS effective date; check for any civilian job between study and active service."
            names=["Erasmus H. Kloman","Ras Kloman"]
            plan="Memoir and publication record, CIA review, Princeton memorial and NPS comparison; check other Kloman filings separately."
            records=[
                ("army","Army artillery","Army artillery trainee","military_assignment","high",B,"1943",None,
                 "Documented in 1943; selected for OSS in November; exact effective date unknown",
                 "strongly_date_bounded",True,"Kloman was in Army artillery training before being selected for OSS in November 1943.",
                 "The CIA review describes this sequence and the memoir description places the recruiting interview during Army training at Fort Bragg. No intervening assignment is shown; this is not civilian employment.",
                 ("cia","book"),("paw","nps")),
                ("princeton","Princeton University","English undergraduate","student","high",B,None,"1943",
                 "Class of 1943; exact early graduation date unknown","documented_prewar",False,
                 "Princeton’s memorial lists Kloman in the class of 1943 and identifies his English major.",
                 "The CIA review and NPS independently place the degree before OSS; schooling is not employment.",
                 ("paw",),("cia","nps")),
            ]
        else:
            identity=("The exact French name and index note agree with the French defence archive and the biographical account naming "
                      "an OSS interpreter with this name. The 1908 Garches identifiers distinguish this person from differently dated Alsatian namesakes.")
            action=("Box 411 and SHD GR 16 P 321082: obtain signed regiment and detachment orders, reconcile January versus February 1944, "
                    "and consult Paris trade directories or the civilian history for a named perfumery.")
            names=["François Klotz","François Victor Klotz"]
            plan="Accented and unaccented name; French defence file index and two published biographical accounts; Paris perfumery and original assignment leads."
            records=[
                ("perfumer",None,"Perfumery manufacturer or industrial perfumer","unknown","medium",C,None,None,
                 "Reported before the 1939–40 mobilization; exact dates unknown","documented_prewar",False,
                 "The French biographical accounts describe François Klotz as a perfumery industrialist in Paris before mobilization.",
                 "A trade is documented; the accounts give neither a perfumery name, employment status nor exact tenure.",
                 ("fn",),("shd",)),
                ("193","193e régiment d’artillerie","Mobilized soldier","military_assignment","medium",C,"1939","1940",
                 "Mobilization reported in 1939–40","documented_prewar",False,
                 "The French biographical accounts place Klotz in the 193rd Artillery Regiment in 1939–40.",
                 "Earlier service predates the 1944 Allied detachment; no original regimental muster was seen.",
                 ("fn",),("shd",)),
                ("spahi","1er Régiment de spahis marocains","French military posting","military_assignment","medium",C,None,None,
                 "Reported after convalescence and before the 1944 detachment; exact dates unknown","probable_immediate",False,
                 "The biographical notice places Klotz with the 1st Moroccan Spahi Regiment before his Allied detachment.",
                 "One account dates the OSS-related posting to January 1944 and the other dates a detachment to the joint office to February. These could be separate orders. No immediate predecessor is asserted without original documents.",
                 ("fn",),("shd",)),
            ]
        for org,as_found,role,kind,conf,quality,date0,date1,precision,basis,immediate,claim,time,supports,context in records:
            key=P+f"{r}-"+org
            school=org=="princeton"
            pub="published" if conf=="high" else "publish_qualified"
            affiliations.append(dict(key=key,person_id=pid,organization_key=P+org if as_found else None,
                organization_name_as_found=as_found,role_title=role,occupation=role if org=="perfumer" else None,
                relationship_type=kind,start_date=date0,end_date=date1,date_precision=precision,
                city="Paris" if org=="perfumer" else "Princeton" if school else None,
                state_or_region="New Jersey" if school else None,
                country="France" if org=="perfumer" else "United States" if r==11 else None,
                immediate_pre_oss=immediate,pre_oss_temporal_basis=basis,identity_confidence="high_confidence",
                claim_confidence=conf,source_quality=quality,publication_status=pub,research_notes=time))
            claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
                claim_type="immediate_pre_oss_affiliation" if immediate else "occupation" if org=="perfumer" else "other_pre_oss_affiliation",
                claim_text=claim,evidence_paraphrase=claim,identity_match_assessment=identity,match_notes=identity,
                temporal_assessment=time,claim_confidence=conf,source_quality=quality,publication_status=pub,
                sources=[dict(source_key=P+k) for k in supports]+[dict(source_key=P+k,support_type="context_only") for k in context]))
        updates.append(dict(person_id=pid,identity_status="high_confidence",identity_evidence=identity,
            name_variants=names,research_status="requires_archival_review",manual_review_required=True,
            archival_review_priority="medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,query_text=f"{expected}: {plan}",
            query_variant_type="historical_occupation_and_military_chronology",outcome="source_reviewed",
            sources_reviewed=5 if r==11 else 3,research_notes=identity,
            rejection_reasons="No named civilian employer was verified; an educational or military institution is not one.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(doc,access_date=DATE) for doc in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
