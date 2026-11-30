"""Replay the first two documentary reviews of printed page 225."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, organization, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1135-p225-opening-"
OUTPUT = ROOT / "research/evidence-page225-opening_batch-1135_2026-11-30.json"
IRVING = "92810c8d-aab9-542d-b89f-dc83ab3c483f"
AYAKO = "f0099e74-a49e-58ab-a8a4-55905ee38de9"
MATCH = (
    "The Bates College oral history, Harvard Law School account and Maine Senate recognition identify the exact distinctive "
    "name and independently document the Army-to-OSS affiliation. The academic dates agree across sources and the military "
    "sequence agrees in the institutional accounts. The indexed protected field is not independently matched."
)


def build():
    index, _, _, _ = official()
    sources = [dict(index, key=P+"index", access_date=DATE, archival_identifier="RG 226, Entry A1-224, Box 364",
                    locator="Printed p. 225, row 26; index name unchanged")]
    material = (
        ("bates","https://scarab.bates.edu/muskie_oh/175/","Isaacson, Irving oral history interview",
         "Irving Isaacson, interviewed by Don Nicoll, Rob Chavira and Stuart O'Brien",
         "Edmund S. Muskie Archives and Special Collections Library, Bates College","1998",
         "Biographical Note; Edmund S. Muskie Oral History Collection 175. Landing page, not reproduction of interview transcript.",B),
        ("harvard","https://hls.harvard.edu/today/cold/","Out from the Cold",
         "Harvard Law School","Harvard Law School","2004-04-01",
         "Class of 1939 and 1944 transfer into OSS, opening paragraphs",B),
        ("senate","https://legislature.maine.gov/uploads/visual_edit/s-20180413.pdf","Maine Senate Advance Journal and Calendar, April 13, 2018",
         "Maine Senate","Maine Legislature","2018-04-13",
         "Physical p. 8, item (4-4); National Guard, Army role in England, OSS orders and postwar law firm",A),
        ("museum","https://mainejewishmuseum.org/maine-jewish-hall-of-fame/","Maine Jewish Hall of Fame",
         "Maine Jewish Museum","Maine Jewish Museum",None,"Judith and Irving Isaacson (2018), Irving chronology",B),
        ("press","https://www.pressherald.com/2018/04/01/irving-isaacson-world-war-ii-spy-and-prominent-lewiston-attorney-dies-at-102/",
         "Irving Isaacson, World War II spy and prominent Lewiston attorney, dies at 102",
         "Dennis Hoey","Portland Press Herald","2018-04-01",
         "Biographical paragraphs with 1939 graduation, one year of law practice, enlistment and postwar joining of Brann and Isaacson",C),
        ("ayako-museum","https://www.historyofjapaneseinny.org/artifacts/ayako-ishigaki-1903-1996/",
         "Ayako Ishigaki (1903–1996)","Digital Museum of the History of Japanese in New York",
         "Digital Museum of the History of Japanese in New York",None,
         "Writer's Life in New York, 1937 contributions and wartime OWI employment; no independent OSS linkage",B),
        ("ayako-robinson","https://discovernikkei.org/en/journal/2020/10/20/ayako-ishigaki/",
         "Ayako Ishigaki: Radical Issei Feminist Writer in Mid-Century America","Greg Robinson",
         "Discover Nikkei, Japanese American National Museum","2020-10-20",
         "1930s periodical and retail work, 1937 column and wartime government roles",C),
    )
    sources.extend(dict(source(P+k,u,t,c,h,d,l,q),access_date=DATE) for k,u,t,c,h,d,l,q in material)
    organizations = [
        organization(P+"bates-org","Bates College","college",organization_id="2533a9c9-23de-5bcd-b523-570ed2674812",
                     city="Lewiston",state_or_region="Maine",normalization_notes="Historical college name preserved; no modern successor substitution is required."),
        organization(P+"harvard-org","Harvard Law School","university law school",organization_id="75c4a523-c627-50a7-8da9-4703663cffd3",
                     city="Cambridge",state_or_region="Massachusetts",normalization_notes="Student status is kept separate from employment."),
        organization(P+"guard-org","National Guard","U.S. military component","military",
                     normalization_notes="The sources say National Guard and do not establish his specific state component or unit."),
        dict(organization(P+"army-org","United States Army","military service","military",
                          organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4"),historical_name="U.S. Army"),
    ]
    rows = (
        ("bates","Bates College","Economics student","student",None,"1936","Graduation year documented",False,B,
         "Irving Isaacson graduated from Bates College in 1936.",
         "Bates records his 1936 graduation, and the Portland Press Herald identifies the degree subject as economics.",
         "Prior education, not an employer; no tuition, salary or start date inferred.",("bates","press"),("senate",)),
        ("harvard","Harvard Law School","Law student","student",None,"1939","Graduation year documented",False,B,
         "Isaacson graduated from Harvard Law School in 1939 before entering military service.",
         "Harvard identifies him with the class of 1939. Bates and the Press Herald place law school before the Army.",
         "The degree was earned before Guard enlistment. This does not show employment by Harvard.",("harvard","bates","press"),("senate",)),
        ("law",None,"Lawyer","unknown","1939","1940","Reported calendar years; precise dates and employing arrangement unknown",False,C,
         "Isaacson practiced law around 1939–1940, before he enlisted.",
         "The museum dates his early law practice to 1939–1940. The Press Herald says he practiced for about a year before enlistment.",
         "The evidence does not identify a firm or prove self-employment. The Senate and the Press Herald say he joined Brann and Isaacson after the war.",
         ("museum","press"),("senate",)),
        ("guard","National Guard","National Guard private","military_assignment",None,None,"Prewar enlistment; unit and day not documented",False,A,
         "Isaacson enlisted as a National Guard private before becoming an Army officer.",
         "The Senate record and museum biography give his initial enlisted status, followed by officer training.",
         "This was earlier military service, not a named civilian employer or a claim that the Guard directly transferred him to OSS.",
         ("senate","museum"),("press",)),
        ("army","Army","Army communications officer posted to England","military_assignment",None,"1944","Year of OSS transfer, not military discharge",True,A,
         "Isaacson was serving as a U.S. Army officer in England when ordered to report to OSS in 1944.",
         "The Maine Senate describes his training in communications and his posting to England before orders to report to OSS. Harvard dates recruitment to 1944.",
         "The last documented affiliation is the Army, at branch level. Neither a specific predecessor unit nor a precise reporting date is established.",
         ("senate","harvard","press"),("bates",)),
    )
    affiliations, claims = [], []
    for key,found,role,kind,start,end,precision,immediate,source_quality,statement,evidence,timing,support,context in rows:
        affiliations.append(dict(
            key=P+key, person_id=IRVING, organization_key=P+key+"-org" if found else None,
            organization_name_as_found=found, role_title=role, occupation=role if key=="law" else None,
            relationship_type=kind, start_date=start, end_date=end, date_precision=precision,
            immediate_pre_oss=immediate, last_civilian_pre_service=False,
            pre_oss_temporal_basis="explicit_immediate" if immediate else "documented_prewar",
            identity_confidence="high_confidence", claim_confidence="high", source_quality=source_quality,
            publication_status="published", research_notes=timing,
        ))
        claims.append(dict(
            key=P+key+"-claim", person_id=IRVING, affiliation_key=P+key, claim_confidence="high",
            claim_type="immediate_pre_oss_affiliation" if immediate else "occupation" if key=="law" else "other_pre_oss_affiliation",
            source_quality=source_quality, publication_status="published", claim_text=statement,
            evidence_paraphrase=evidence, identity_match_assessment=MATCH, temporal_assessment=timing, match_notes=MATCH,
            sources=[*(dict(source_key=P+s) for s in support),
                     *(dict(source_key=P+s,support_type="context_only") for s in ("index", *context))],
        ))
    irving_next = "Request Box 364 for the original transfer order, last Army unit, and last civilian employer or evidence of independent practice."
    ayako_next = "Check Box 365 and dated OWI personnel files for a signed identity or alias and service sequence; do not treat a byline as payroll."
    ayako_match = (
        "The published biography fits the distinctive exact name and documents wartime federal translation work. "
        "It does not independently establish this file's relationship to OSS, and no protected field or dated intake was found."
    )
    updates = [
        dict(person_id=IRVING,identity_status="high_confidence",identity_evidence=MATCH,
             name_variants=["Irving “Ike” Isaacson"],personnel_category="commissioned_army_officer",commissioned_officer=True,
             research_status="needs_temporal_review",next_action=irving_next,manual_review_required=True,archival_review_priority="medium"),
        dict(person_id=AYAKO,identity_status="probable",identity_evidence=ayako_match,
             research_status="needs_identity_review",next_action=ayako_next,manual_review_required=True,archival_review_priority="high"),
    ]
    attempts = [
        dict(key=P+"irving-attempt",person_id=IRVING,source_adapter="manual_primary_source_review",attempt_number=1,
             started_at=DATE+"T04:16:00-05:00",completed_at=DATE+"T04:21:00-05:00",
             query_text="Printed p. 225/26; Irving Isaacson, 1936 Bates, 1939 Harvard Law, early employer, National Guard, Army and OSS.",
             query_variant_type="institutional_and_official_chronology",outcome="source_reviewed",sources_reviewed=6,
             research_notes="Two schools, unnamed law practice and Guard/Army assignments. The Senate confirms officer training and later grade.",
             rejection_reasons="The last named law firm in the biographical sources is postwar. Do not infer prewar employment from ownership, family, or later career.",
             next_action=irving_next,research_agent_version=P+"v1"),
        dict(key=P+"ayako-attempt",person_id=AYAKO,source_adapter="manual_primary_source_review",attempt_number=1,
             started_at=DATE+"T04:16:00-05:00",completed_at=DATE+"T04:21:00-05:00",
             query_text="Printed p. 225/40; Ayako Ishigaki, Ayako Tanaka and Haru Matsui author search variants, 1930s periodicals, OWI and OSS.",
             query_variant_type="author_alias_and_wartime_appointments",outcome="candidate_found",sources_reviewed=3,
             research_notes=ayako_match+" The museum and Robinson identify 1930s publishing work and later OWI service; in the research record only.",
             rejection_reasons="Do not infer employment from columns, immediate OSS entry from wartime OWI service, or adopt the author aliases before linking the index.",
             next_action=ayako_next,research_agent_version=P+"v1"),
    ]
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 225 opening reviewer",sources=sources,
                organizations=organizations,affiliations=affiliations,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__ == "__main__":
    bundle = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
