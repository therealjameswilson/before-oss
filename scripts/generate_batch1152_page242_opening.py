"""First source reviews on page 242: Katek and Kattenburg."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1152-p242-opening-"
OUT = ROOT / "research/evidence-page242-opening_batch-1152_2026-11-30.json"
KA = "7a4a7744-d628-5e32-a750-a1cd7a29afbf"
KB = "baaeffe2-fc9f-5de1-8634-8a1622b19539"
H = "high_confidence"
MATCH = {
    KA: ("The index lists Major Charles Katek in Box 393. Žáček identifies the man using RG 226, Entry 224, "
         "Box 393, Folder Katek, Charles, including the placement questionnaire. Lukeš separately identifies "
         "the major and the same wartime service, dissertation institution, and earlier employment."),
    KB: ("The index prints Paul M. Kattenburg in Box 393. The name heading and first-person account in "
         "the foreign-affairs interview match the distinctive name and directly establish OSS service. The "
         "University of South Carolina papers independently supply the full middle name and Army training chronology."),
}
ACTION = {
    KA: ("Compare the cited May 1943 placement questionnaire, August 1942 appointment and Army commission "
         "orders, and any Northwestern or Morton payroll documents, to resolve the last civilian post."),
    KB: ("Check the Box 393 personnel jacket, Army training orders, and the University of South Carolina "
         "military series for exact training and OSS assignment dates and any earlier civilian work."),
}


def build():
    def src(tag, *args, **kw):
        return dict(source(P+tag,*args), **kw)

    idx = official()[0]
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=242",locator="Printed p. 242, rows 9 and 23",
             archival_identifier="RG 226, Entry A1-224, Box 393",rights_notes="Quoted index names only; protected fields remain private."),
        src("zacek","https://czasopisma.ipn.gov.pl/index.php/arpl/article/download/2648/2612/3803#page=2",
            "Charles Katek, a Friend Devoted to Our Cause: A Case of American-Czechoslovak Intelligence Cooperation, 1943–1945 (1948)",
            "Pavel Žáček","Aparat Represji w Polsce Ludowej 1944–1989, Institute of National Remembrance","2024",
            "Printed pp. 305–306, notes 2, 5 and 7; employment and first OSS appointment",
            C,archival_identifier="DOI 10.48261/arprl242210; cites RG 226, Entry 224, Box 393, Folder Katek, Charles"),
        src("lukes","https://www.ustrcr.cz/data/pdf/publikace/securitas-imperii/no15/010-041.pdf#page=11",
            "Selhání tajných služeb: Československo 1945–1948","Igor Lukeš",
            "Securitas Imperii; Institute for the Study of Totalitarian Regimes","2009",
            "Printed pp. 20–21; vocational chronology, doctoral studies and OSS major grade",
            C,archival_identifier="Securitas Imperii 15 (2009), pp. 10–41"),
        src("kat-oh","https://tile.loc.gov/storage-services/service/mss/mfdip/2007/2007kat01/2007kat01.pdf",
            "Interview with Paul M. Kattenburg","Paul M. Kattenburg; interviewer Charles Stuart Kennedy",
            "Association for Diplomatic Studies and Training; Library of Congress",None,
            "Opening background discussion, first-person sequence of Chapel Hill, Army basic training, Harvard ASTP and OSS",
            A,archival_identifier="Library of Congress Foreign Affairs Oral History Collection, 2007kat01"),
        src("kat-papers","https://d2sw33r0wd4m0d.cloudfront.net/findingaids/scpc/Kattenburg.pdf",
            "The Papers of Paul Maurice Kattenburg","South Carolina Political Collections",
            "University of South Carolina Libraries",None,"Printed pp. 14–15, education and active-duty folders; biographical note",
            B),
    ]
    orgs = []

    def org(tag,name,as_found,kind,sector,city=None,state=None,id=None,notes=None):
        orgs.append(dict(key=P+tag,organization_id=id,canonical_name=name,historical_name=as_found,
                         organization_type=kind,sector=sector,city=city,state_or_region=state,country="United States",
                         normalization_notes=notes))

    org("northwestern","Northwestern University","Northwestern University","university","academia_and_research","Evanston","Illinois",
        "010d3e98-f501-58c2-a2ad-ba0dc45aaf81","Existing canonical organization reused.")
    org("illinois","University of Illinois","University of Illinois","university","academia_and_research",
        "Urbana","Illinois","190e4f75-64f8-5ea9-aac2-b620b3a8f195")
    org("moving","Katek Bros Transport and Storage","Katek Bros Transport and Storage","moving and storage business","business_and_industry",
        notes="Both articles identify the family's moving business; Lukeš calls it Katek Brothers Moving Company. Legal name was not checked separately.")
    org("mortonhs","Morton High School","Morton High School","secondary school","academia_and_research",
        notes="Preserve the high-school name used for the early appointment; do not silently replace it with a modern successor.")
    org("morton","Morton Junior College & High School","Morton Jr. College & High School","educational institution","academia_and_research",
        notes="Žáček uses the combined institutional name; Lukeš calls the teaching site Morton College. Earlier high-school-only job tracked separately.")
    org("ywca","Young Women's Christian Association of Chicago","Young Women’s Christian Association of Chicago",
        "civic and social-service organization","labor_nonprofit_and_religion","Chicago","Illinois")
    org("labor","Illinois State Labor Department","Illinois State Labor Department","state agency","state_or_local_government",
        None,"Illinois",notes="Agency name as given by Žáček. No modern agency substitution.")
    org("federation","Western Electric Employees’ Federation","Western Electric Employees’ Federation","employee organization",
        "labor_nonprofit_and_religion",notes="The named organization is the employee association, not the Western Electric company.")
    org("astp","Army Specialized Training Program","Army Specialized Training Program","military training program","military",
        id="fca60c0c-b288-54f2-b3a9-5ab0370f00eb",
        notes="An Army training assignment, not a civilian employer or university affiliation unless separately documented.")
    org("harvard","Harvard University","Harvard University","university","academia_and_research",
        id="45ddf347-21c6-59f5-a8ae-517418adf941")
    org("unc","University of North Carolina at Chapel Hill","University of North Carolina at Chapel Hill","university",
        "academia_and_research","Chapel Hill","North Carolina","9cc015ac-3491-56a3-aa28-f56963885d3c",
        "Existing canonical organization reused; the 1948 staff list establishes affiliation but not the relationship type.")

    affiliations, claims = [], []

    def add(pid,tag,org_tag,wording,relation,role,precision,statement,timing,refs,conf="medium",quality=C,
            kind="other_pre_oss_affiliation",basis="documented_prewar",immediate=False):
        key=P+tag
        visibility={"high":"published","medium":"publish_qualified","conflicting":"conflicting"}[conf]
        if relation:
            affiliations.append(dict(key=key,person_id=pid,organization_key=P+org_tag if org_tag else None,
                                     organization_name_as_found=wording,relationship_type=relation,role_title=role,
                                     employer_name_status="named" if relation=="employment" else None,
                                     date_precision=precision,immediate_pre_oss=immediate,pre_oss_temporal_basis=basis,
                                     identity_confidence=H,claim_confidence=conf,source_quality=quality,publication_status=visibility,
                                     research_notes=timing))
        row=9 if pid==KA else 23
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key if relation else None,claim_type=kind,claim_text=statement,
                           evidence_paraphrase=statement,identity_match_assessment=MATCH[pid],match_notes=MATCH[pid],temporal_assessment=timing,
                           claim_confidence=conf,source_quality=quality,publication_status=visibility,
                           sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 242, row {row}, Box 393"),
                                    *[dict(source_key=P+s,support_type=t) for s,t in refs]]))

    S, X, CT = "supports", "contradicts", "context_only"
    add(KA,"morton-teaching","morton","Morton Jr. College & High School","employment","Teacher of history, law and politics",
        "Pre-OSS teaching; accounts do not agree on start and final sequence",
        "Both studies identify Katek as a teacher at Morton before OSS; Žáček identifies history, law and politics as subjects.",
        "Žáček reports a return to Morton in September 1935. Lukeš places a Morton job after the Northwestern degree and before Army entry. "
        "The overlapping teaching evidence is not taken as proof of the last employer or exact job dates.",(("zacek",S),("lukes",S)),"high")
    add(KA,"moving","moving","Katek Bros Transport and Storage","employment","Furniture and piano mover",
        "Early civilian work; dates and formal payroll terms not known",
        "Katek worked in the family moving business, including moving furniture and pianos.",
        "Both studies identify his work in the business, though they use different names for it. Neither locates the work immediately before OSS.",
        (("zacek",S),("lukes",S)),"high")
    add(KA,"northwestern-teaching","northwestern","Northwestern University","employment","Teacher of European history",
        "Pre-OSS role as reported by Žáček; appointment dates not established",
        "Žáček reports that Katek taught European history at Northwestern before entering federal service.",
        "The study cites the OSS placement questionnaire. The first appointment has not been checked against a payroll record, "
        "and Lukeš presents a different final employment and military sequence.",(("zacek",S),("lukes",CT)),basis="temporal_relation_uncertain")
    add(KA,"transition-conflict",None,None,None,None,None,
        "The two accounts do not agree on which post immediately preceded Katek’s first OSS assignment.",
        "Žáček cites the questionnaire for an account of Northwestern teaching continuing to federal service and cites the August 24, 1942 OSS record. "
        "Lukeš instead places a Morton teaching job, Army entry and officer-candidate training after the Northwestern doctorate and before OSS. "
        "The printed major grade is later wartime evidence, not proof of the order. No immediate or last-civilian flag is set.",
        (("zacek",S),("lukes",X)),"conflicting",kind="immediate_pre_oss_affiliation",basis="temporal_relation_uncertain")
    for tag,org_tag,wording,relation,role,precision,statement in (
        ("morton-initial","mortonhs","Morton High School","employment","Social-sciences teacher and athletics coach",
         "Appointment reported in 1932","Žáček reports an early teaching and coaching appointment at Morton High School in 1932."),
        ("ywca","ywca","Young Women’s Christian Association of Chicago","employment","Economics research assistant",
         "January 1934 appointment reported","Žáček reports that Katek became an economics research assistant for social work at the Chicago YWCA."),
        ("labor","labor","Illinois State Labor Department","employment","Assistant supervisor of economic research",
         "November 1934 to September 1935 reported","Žáček places Katek in economic research for the Illinois State Labor Department in 1934–35."),
        ("federation","federation","Western Electric Employees’ Federation","professional_affiliation","Part-time economics consultant",
         "1938–1940 reported","Žáček reports part-time consulting for the Western Electric Employees’ Federation, not a job with Western Electric."),
        ("illinois-study","illinois","University of Illinois at Urbana-Champaign","student","History and economics student",
         "Attendance and degree dates differ across accounts","The two studies place Katek at the University of Illinois before his graduate studies."),
    ):
        add(KA,tag,org_tag,wording,relation,role,precision,statement,
            ("Student status is not employment. No exact undergraduate endpoint is selected." if relation=="student" else
             "Earlier documented role, not the immediate predecessor. No additional payroll terms are inferred."),
            (("zacek",S),("lukes",S)) if relation=="student" else (("zacek",S),))
    add(KA,"northwestern-study","northwestern","Northwestern University","student","Graduate student in history",
        "Doctorate reported in 1942; exact defense date not selected",
        "Katek pursued graduate study in history at Northwestern and received his doctorate in 1942.",
        "The two sources corroborate the degree year but differ in their descriptions of defense timing. This is education, not in itself a teaching appointment.",
        (("zacek",S),("lukes",S)),"high")
    add(KB,"kat-astp","astp","Army Specialized Training Program","military_assignment","Army language and area trainee at Harvard",
        "Papers group Harvard/ASTP under 1943–1944; transfer date unknown",
        "Kattenburg recalled going from Army language and area training at Harvard into OSS.",
        "The interview explicitly places OSS after Army basic training and the Harvard assignment. The papers corroborate the program; no exact transfer date or paid teaching is asserted.",
        (("kat-oh",S),("kat-papers",S)),"high",A,"immediate_pre_oss_affiliation","explicit_immediate",True)
    add(KB,"kat-harvard","harvard","Harvard","student","Army-assigned Chinese language and area student",
        "Harvard/ASTP recorded under 1943–1944; no exact attendance endpoints",
        "Kattenburg studied Chinese at Harvard under an Army training assignment.",
        "The Harvard study is an educational affiliation concurrent with the Army assignment. It was not civilian employment.",
        (("kat-oh",S),("kat-papers",S)),"high",A)
    add(KB,"kat-unc","unc","University of North Carolina at Chapel Hill","student","Undergraduate scholarship student",
        "Enrolled by early 1941 by his account; papers group UNC material under 1940–1943",
        "Kattenburg was an undergraduate scholarship student at the University of North Carolina at Chapel Hill before Army service.",
        "The papers describe the earlier university period. Neither source treats his scholarship as employment; the folder dates do not set an exact enrollment day.",
        (("kat-oh",S),("kat-papers",S)),"high",A)

    cases=((KA,9,"verified_employer_found","Personnel questionnaire and August 1942 first OSS record as cited by Žáček; compare Lukeš and earlier employers.",3),
           (KB,23,"requires_archival_review","First-person oral history and archival finding aid; compare Army training to civilian education and first OSS posting.",3))
    updates=[dict(person_id=pid,identity_status=H,identity_evidence=MATCH[pid],manual_review_required=True,
                  research_status=status,next_action=ACTION[pid],archival_review_priority="medium",
                  **({"name_variants":["Paul Maurice Kattenburg"]} if pid==KB else {}))
             for pid,row,status,query,n in cases]
    attempts=[dict(key=P+f"review-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                   started_at=DATE+"T11:35:00-05:00",completed_at=DATE+"T11:38:30-05:00",
                   query_text=f"Printed p. 242/{row}, Box 393: {query}",query_variant_type="archival_first_person_and_source_chronology",
                   outcome="source_reviewed",sources_reviewed=n,research_notes=MATCH[pid],
                   rejection_reasons="The final Katek sequence differs across sources; no precise immediate or last civilian employer is asserted."
                   if pid==KA else "Student status is not employment; no civilian employer was established.",
                   next_action=ACTION[pid],research_agent_version=P+"v1") for pid,row,status,query,n in cases]
    return dict(bundle_version=P+"v1",reviewer="Before OSS archival reviewer",sources=[dict(s,access_date=DATE) for s in docs],
                organizations=orgs,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True,help="Verified working SQLite checkpoint")
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        targets=db.execute("""
            SELECT r.source_row_number,r.box_number,r.first_name_raw,r.last_name_raw,p.person_id,p.research_status
            FROM source_records r JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE r.source_page=242 AND r.source_row_number IN (9,23)
            ORDER BY r.source_row_number
        """).fetchall()
        if targets!=[(9,393,"Charles","Katek",KA,"not_started"),(23,393,"Paul","Kattenburg",KB,"not_started")]:
            raise ValueError("Page 242 first-review targets changed; verify the current checkpoint")
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
