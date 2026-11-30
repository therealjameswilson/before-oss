"""Replay reviewed Army comparisons and sourced career evidence for page 207."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

P = "b1117-p207-army-careers-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page207-army-careers_batch-1117_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1117_page207_army_careers.csv"
JOSEPH = "1a170a7f-c6c4-5e88-956e-41dc4590d7b8"
DAVID = "b7a6d1e8-3e48-5b1e-8474-fcf24c9aa839"
FRANCIS = "4070e958-f878-56e6-a73b-a6f4cdb9ff43"
JANE = "b1705e6b-c2a6-5ed2-9447-6e7886fb9c71"
GEORGE = "f59ba7bb-7745-5c44-a256-d0c8a27867fc"
HOLD_999 = ("The official file records code 999. A period-specific definition sufficient to establish a civilian status "
            "for this entry was not verified. Do not infer unemployment, retirement, study or a named occupation.")
JOSEPH_ID = ("The 1944 OSS board minutes name Joseph L. Hilger and repeat the protected field in the index. "
             "The minutes give his Army and OSS dates and identify him as an Army staff sergeant.")
DAVID_ID = ("Princeton's memorial gives the uncommon full name David Baines Higginbottom and explicitly identifies "
            "OSS service following his Army aviation career. It also identifies his undergraduate subject and class.")
FRANCIS_ID = ("Two contemporary sources independently name Francis Higuchi as an instructor at the Navy school in "
              "Boulder. Neither supplies the index's middle initial, a protected match, or a direct OSS appointment link. "
              "The distinctive name and wartime language work make this a credible but unresolved identification.")
JANE_NOTE = ("Psychology sources mention a Jane Hildreth. Neither the scholarly prosopography nor the research-history "
             "article independently ties that name and work to the middle initial B or this OSS filing. The research role, "
             "name variants and university are not assigned to the indexed person.")
GEORGE_NOTE = ("The protected field retrieves George J. Egreczky, not George J. Hilger. No contemporary record "
               "bridges the different surnames. The other entry's coded work is not attributed to Hilger.")

# Printable codebook location and historically bounded occupation, not employer.
ROWS = """1|f0960f49-d9ca-5eb1-9915-d6548767eedb|Robert G. Hiden|7a03c082-dd0d-5a5f-89a1-38feebabe72b|1943-09-07|043|171, 0-43|Decorator or window dresser
6|4dfb4f47-d5b8-5307-9b9b-67db0aa32541|Asher Hiesiger|d651a9c3-ade6-582d-aae1-6dfe65d05d58|1942-12-01|018|170, 0-18|Industrial engineer
7|e1d8551a-58c4-567b-9a1d-a144d637966d|Guy L. Hiestand|0fca8178-4915-5bd4-9759-2e089fb30063|1942-04-29|768|174, 7-68 and 173, skill key|Semiskilled packing, filling, labeling, marking, bottling or related work
10|8e0ca9d3-3e22-5f9f-8b39-09a048ffb7b4|Horace A. Higdon|728b9963-c52a-55cc-a10d-adcbf095a436|1943-12-14|105|171, 1-05|General office clerk
16|fd238190-3165-5cd8-b0c7-449e66b0825f|Michael Higgins|098f0481-1cb9-5304-804a-7ae952c9a38e|1943-02-15|137|171, 1-37|Stenographer or typist
18|9b03db59-43f7-51b7-8f17-8f2650609c96|Stephen Higgins|9267335a-799d-5151-81f4-f2c6b15271df|1941-01-13|999||
19|ad180a11-eb67-5da5-ac01-2ab983fc70b2|George E. Higgs|847715a5-d84b-5d56-9bac-c902e26968f3|1941-03-11|999||
20|c2bde227-4e69-5858-9151-e84d3e8ef751|Andrew R. Hightower|8416c167-e50f-59d1-9d41-2ea4afc0dbfb|1941-08-20|138|171, 1-38; 304|Stock clerk
21|8f78f624-cd0e-547d-9166-4cba56715c6e|James A. Hightower Jr.|01f5eb58-fa08-53f7-ae32-2da73ffc3037|1942-07-20|402|173, 4,6,8-02 and skill key|Skilled bakery-products production work, not elsewhere classified
29|2e03b627-bd5a-5b19-974c-250500da0afc|Roger E. Hilkert|5a9f84e8-0bf3-547a-aff2-8bb50dfb8663|1943-04-12|083|171, 0-83; 304|Official of a lodge, society, union or similar organization
30|3be5b2fb-bcd3-52bf-9cf7-89825eb02095|Aden E. Hill|7c7bb05e-eecc-5b8c-a4aa-e337b2e9365f|1941-04-05|316|172, 3-16|Farm hand on a general farm
36|e2b01548-d34a-5a68-9460-e275e13822de|David G. Hill|d24a1bec-ce09-5199-8261-dd2fa17ceeb3|1941-06-25|175|171, 1-75|Salesperson"""

EXTRAS = {
    1: ("hiden", "The similarly named newspaper publisher died in 1925; none of that career is assigned to the person with the verified 1943 Army entry."),
    6: ("hiesiger-law", "The law school lists a 1948 class year. The 1942 Army category does not establish an engineering employer and the later law listing does not establish earlier law practice."),
    29: ("hilkert-radio", "A 1978 trade publication gives later radio sales work. It is not evidence of radio employment or of a named organization behind the 1943 code."),
}

MATERIALS = (
    ("hiden", "https://upload.wikimedia.org/wikipedia/commons/b/bd/Editor_and_Publisher_1925-12-05-_Vol_58_Iss_28_%28IA_sim_editor-publisher_1925-12-05_58_28%29.pdf",
     "Editor and Publisher, December 5, 1925", "Editor and Publisher", "Digitized copy via Internet Archive", "1925-12-05",
     "Death notice for the Birmingham and Richmond newspaper publisher R. G. Hiden; excludes that namesake", C),
    ("hiesiger-law", "https://www.brooklaw.edu/media/opgmjksr/lawnotesfall2012.pdf",
     "Brooklyn Law Notes, Fall 2012", "Brooklyn Law School", "Brooklyn Law School", "2012",
     "In Memoriam, class of 1948; not evidence of a prewar legal employer", B),
    ("hilkert-radio", "https://www.worldradiohistory.com/Archive-BC/BC-1978/1978-12-04-BC.pdf",
     "Broadcasting, December 4, 1978", "Broadcasting", "World Radio History", "1978-12-04",
     "Trade personnel notice for Roger E. Hilkert; not a wartime work record", C),
    ("hoover", "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full",
     "Office of Strategic Services board proceedings in Italy", "Office of Strategic Services",
     "Hoover Institution Library & Archives, Goodfellow papers", "1944-05",
     "Printed p. 72, interview XXII; release HIA-GOODFELLOW-4-A-9-9-9; protected field comparison withheld", A),
    ("princeton", "https://paw.princeton.edu/memorial/david-baines-higginbottom-41",
     "David Baines Higginbottom ’41", "Princeton Alumni Weekly", "Princeton Alumni Weekly, Princeton University",
     None, "Memorial; wartime chronology and history studies; unrelated personal details not used", B),
    ("sentinel", "https://upload.wikimedia.org/wikipedia/commons/8/83/Heart_Mountain_Sentinel_%28Vol._2%2C_no._1_-_January_1%2C_1943%29_-_DPLA_-_81a0d131b5338004cf08932087469648.pdf",
     "Heart Mountain Sentinel, January 1, 1943", "Heart Mountain Sentinel", "Digital Public Library of America scan", "1943-01-01",
     "Article on departures from Heart Mountain; Francis Higuchi accepting a Colorado naval school instructor position", C),
    ("manchuria", "https://upload.wikimedia.org/wikipedia/commons/4/42/NDL4010300_Report_on_Manchurian_highway_and_waterway_transportation%2C_12_March_1943._Report_No._19-b%2822%29%2C_USSBS_Index_Section_6.pdf",
     "Report on Manchurian highway and waterway transportation, March 12, 1943", None,
     "National Diet Library reproduction; U.S. Strategic Bombing Survey reference files", "1943-03-12",
     "NDL PID 4010300, Report No. 19-b(22), attached informant biography headed Francis Higuchi, March 1–6 interview", A),
    ("java", "https://java-us.org/wp-content/uploads/2023/09/8.pdf",
     "Military Intelligence Service Registry, merged alphabetical list", "Japanese American Veterans Association",
     "Japanese American Veterans Association", None, "Row 2116, Higuchi, Francis; faculty, civilian", B),
    ("psychology", "https://gwern.net/doc/psychology/animal/1993-dewsbury.pdf",
     "On publishing controversy: Norman R. F. Maier and the genesis of seizures", "Donald A. Dewsbury",
     "American Psychologist; mirror", "1993", "Research-history discussion of a same-name coauthor; not an OSS linkage", C),
)


def build():
    sources = [dict(s, key=P+k, access_date=DATE) for s,k in zip(official(), ("index","army","tech","codes"), strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 332–333", locator="Printed p. 207; protected values not reproduced")
    sources[1]["locator"] = "ASNEF.FIN.DAT; private page 207 comparisons"
    sources[3]["locator"] = "Physical pp. 170–174 and 304; numeric entries and skill-level key"
    sources.extend(dict(source(P+k, url, title, author, repo, day, loc, quality), access_date=DATE)
                   for k,url,title,author,repo,day,loc,quality in MATERIALS)
    orgs = [
        dict(key=P+"illinois", canonical_name="State of Illinois", historical_name="State of Illinois",
             sector="state_or_local_government", organization_type="state government", state_or_region="Illinois", country="United States",
             normalization_notes="The record does not name a department or office."),
        dict(key=P+"army-org", organization_id="28a26f92-78af-5a1a-9c09-a843eb5975b4", canonical_name="United States Army",
             historical_name="U.S. Army", sector="military", organization_type="military service", country="United States"),
        dict(key=P+"princeton-org", organization_id="ad6bb38c-850a-50e4-b092-d33163c93875", canonical_name="Princeton University",
             historical_name="Princeton University", sector="academia_and_research", organization_type="university",
             city="Princeton", state_or_region="New Jersey", country="United States"),
        dict(key=P+"naval-school", organization_id="1fa7fc4e-b1c2-5794-94e2-986180d3820f",
             canonical_name="United States Navy Japanese Language School", historical_name="Naval Intelligence Language School",
             sector="military", organization_type="United States Navy language school", city="Boulder", state_or_region="Colorado",
             country="United States", aliases=["Navy Japanese Language School", "Boulder Navy Language School"],
             normalization_notes="Civilian instruction at the Navy school is not commissioned service or proof of a University faculty line."),
    ]
    people, attempts, claims, affs, decisions = [], [], [], [], []

    def ref(k, locator=None, support="context_only"):
        return dict(source_key=P+k, locator_override=locator, support_type=support)

    def indexed(row):
        return ref("index", f"Printed p. 207/{row}, Box {332 if row < 12 else 333}")

    def review(row, pid, name, status, identity_status, identity, note, refs, step, rejected=0, **extra):
        next_action = f"Review Box {332 if row < 12 else 333}. {step}"
        people.append(dict(person_id=pid, identity_status=identity_status, identity_evidence=identity,
                           research_status=status, manual_review_required=True,
                           archival_review_priority="medium" if status == "occupation_only_found" else "high",
                           next_action=next_action, **extra))
        labels = ", ".join(r["source_key"].removeprefix(P) for r in refs)
        attempts.append(dict(key=P+f"attempt-{row}", person_id=pid, source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 207/{row}: "{name}"; official wartime records, exact-name OSS, earlier occupation; reviewed {labels}.',
                             query_variant_type="page207_occupation_and_pre_oss_career", attempt_number=1,
                             started_at=DATE+"T21:33:00-05:00", completed_at=DATE+"T21:37:30-05:00",
                             outcome="source_reviewed", sources_reviewed=len(refs), candidate_sources_rejected=rejected,
                             rejection_reasons=note if rejected else None, research_notes=note, next_action=next_action,
                             research_agent_version=VERSION))

    def claim(key, pid, kind, statement, note, identity, timing, refs, *, link=None, quality=A, confidence="high", pub="published"):
        claims.append(dict(key=P+key, person_id=pid, claim_type=kind, claim_text=statement, affiliation_key=link,
                           evidence_paraphrase=note, identity_match_assessment=identity, temporal_assessment=timing,
                           source_quality=quality, claim_confidence=confidence, publication_status=pub, match_notes=identity, sources=refs))

    for line in ROWS.splitlines():
        row,pid,name,cid,day,code,loc,role = line.split("|")
        row = int(row)
        timing = OBSERVATION + (" The entry predates OSS's establishment." if day < "1942-06-13"
                                else " Its date does not establish sequence relative to the person's first OSS assignment.")
        evidence = EXACT
        if row == 16:
            evidence += " The Army row supplies a middle initial absent from the index; the indexed spelling is retained."
        elif row == 21:
            evidence += " The Army display field omits Junior; the printed index suffix is retained."
        refs = [indexed(row), ref("army", f"Protected crosswalk; entry dated {day}", "supports"), ref("tech")]
        if role:
            refs.append(ref("codes", "Physical p. " + loc, "supports"))
        note = ("The category does not identify an employer, workplace or narrower job title. " + timing) if role else HOLD_999
        if row in EXTRAS:
            src, warning = EXTRAS[row]
            refs.append(ref(src))
            note += " " + warning
        review(row,pid,name,"occupation_only_found" if role else "requires_archival_review","high_confidence",evidence,note,refs,
               "Identify the civilian employer separately and establish any military or government assignment before OSS.",
               int(row == 1))
        decisions.append((cid, "accepted", evidence + (" " + HOLD_999 if not role else "")))
        if not role:
            claim(f"identity-{row}",pid,"identity","The Army comparison corroborates identity but supplies no verified civilian status.",
                  HOLD_999,evidence,timing,refs,pub="publish_qualified")
            continue
        known = day < "1942-06-13"
        link = P+f"occupation-{row}"
        pub = "published" if known else "publish_qualified"
        affs.append(dict(key=link, person_id=pid, role_title=role, occupation=role, relationship_type="unknown",
                         start_date=day, end_date=day, date_precision="Single dated Army-entry observation; tenure not asserted",
                         pre_oss_temporal_basis="documented_prewar" if known else "temporal_relation_uncertain",
                         identity_confidence="high_confidence", source_quality=A, claim_confidence="high",
                         publication_status=pub, research_notes=note))
        claim(f"occupation-claim-{row}",pid,"occupation",f"The Army entry dated {day} records the civilian category: {role}.",
              note,evidence,timing,refs,link=link,pub=pub)

    grefs = [indexed(27), ref("army", "Different surname in protected comparison", "contradicts"), ref("tech")]
    review(27,GEORGE,"George J. Hilger / George J. Egreczky","needs_identity_review","conflicting",
           GEORGE_NOTE,GEORGE_NOTE,grefs,"Check the original jacket or correction forms for a documented identifier or surname change.",1)
    claim("george-id",GEORGE,"identity","A different surname prevents linking the protected Army comparison.",
          GEORGE_NOTE,GEORGE_NOTE,"No career sequence established.",grefs,confidence="medium",pub="publish_qualified")
    decisions.append(("e60ae168-e40c-5ac3-8b30-8354a4a934d0", "rejected", GEORGE_NOTE))

    jrefs = [indexed(28), ref("hoover", support="supports")]
    review(28,JOSEPH,"Joseph L. Hilger","verified_employer_found","confirmed",JOSEPH_ID,
           "The board proceedings name the State of Illinois as civilian employer and separately date Army entry in March 1942 "
           "and assignment to OSS in August 1943. The department, payroll period and immediately prior Army posting are not named.",
           jrefs,"Identify the state department and final Army posting before the August 1943 assignment.",
           commissioned_officer=False, personnel_category="enlisted_army_personnel")
    drefs = [indexed(12), ref("princeton", support="supports")]
    review(12,DAVID,"David B. Higginbottom / David Baines Higginbottom","requires_archival_review","high_confidence",DAVID_ID,
           "Princeton documents undergraduate history studies, Army entry in 1941, and later OSS service. It gives no prewar employer.",
           drefs,"Find an exact OSS transfer date, earlier unit and any independent pre-service employer.",
           name_variants=["David Baines Higginbottom"])
    frefs = [indexed(22), ref("sentinel",support="supports"), ref("manchuria",support="supports"), ref("java")]
    review(22,FRANCIS,"Francis M. Higuchi / Francis Higuchi","needs_identity_review","probable",FRANCIS_ID,
           "Evidence for the instructor is strong; evidence linking him to this filing and dating the role relative to OSS is not.",
           frefs,"Find full name and OSS appointment in the jacket; check the Navy school archive for exactly who employed him.")
    arefs = [indexed(25), ref("psychology")]
    review(25,JANE,"Jane B. Hildreth / Jane Hildreth","needs_identity_review","ambiguous",JANE_NOTE,JANE_NOTE,
           arefs,"Compare identity, wartime work, and any recorded name variants against the original personnel file.")

    def role(k,pid,org,as_found,title,relation,date,precision,basis,identity,who,statement,timing,refs,q,
             confidence="high",pub="published",**extra):
        link = P+k
        affs.append(dict(key=link,person_id=pid,organization_key=P+org,organization_name_as_found=as_found,
                         role_title=title,relationship_type=relation,start_date=date,date_precision=precision,
                         pre_oss_temporal_basis=basis,identity_confidence=who,claim_confidence=confidence,
                         publication_status=pub,source_quality=q,research_notes=timing,**extra))
        claim(k+"-claim",pid,"other_pre_oss_affiliation",statement,timing,identity,timing,refs,link=link,
              quality=q,confidence=confidence,pub=pub)

    role("hilger-illinois",JOSEPH,"illinois","State of Illinois","Accountant","employment",None,"Civilian work before Army entry in 1942; dates unknown",
         "documented_prewar",JOSEPH_ID,"confirmed","Joseph L. Hilger worked as an accountant for the State of Illinois before Army service.",
         "The official board record names this civilian employer. It does not identify the department or state that this was the last civilian job.",
         jrefs,A,confidence="confirmed")
    role("hilger-army",JOSEPH,"army-org","Army","Army service; pre-OSS unit unconfirmed","military_assignment","1942-03","Army entry month; not a tenure end",
         "documented_prewar",JOSEPH_ID,"confirmed","Joseph L. Hilger entered the U.S. Army in March 1942 and was assigned to OSS in August 1943.",
         "The dated assignments establish the sequence at service level, not the last Army unit or whether duties changed immediately before transfer.",
         jrefs,A,confidence="confirmed")
    role("higginbottom-student",DAVID,"princeton-org","Princeton","History student, Class of 1941","student",None,
         "Class of 1941; undergraduate attendance preceded Army service", "documented_prewar",DAVID_ID,"high_confidence",
         "David Baines Higginbottom studied history at Princeton before joining the Army in 1941.",
         "The memorial gives a class year and field of study. It does not identify Princeton as a workplace.",drefs,B)
    role("higginbottom-army",DAVID,"army-org","Army","Army service; radar training, then aviation cadet","military_assignment","1941-07",
         "Army entry July 1941; cadet from December 1942; no OSS start date", "documented_prewar",DAVID_ID,"high_confidence",
         "David Baines Higginbottom entered the Army in July 1941 and trained in radar and aviation before OSS.",
         "Princeton's memorial sequences Army aviation before OSS, but does not establish the last prior Army office or transfer date.",drefs,B)
    role("higuchi-boulder",FRANCIS,"naval-school","Navy Language School, University of Colorado","Japanese language instructor",
         "professional_affiliation","1943-01-01","Appointment reported January 1943; in post March 1943; tenure dates not asserted",
         "temporal_relation_uncertain",FRANCIS_ID,"probable",
         "Contemporary sources describe a Francis Higuchi teaching at the Navy language school in Boulder; the OSS identity link is provisional.",
         "The newspaper and official March report corroborate the dated teaching role. They do not establish his OSS sequence or payroll agency.",
         frefs,A,confidence="medium",pub="publish_qualified",city="Boulder",state_or_region="Colorado",country="United States")
    return dict(bundle_version=VERSION, reviewer="Before OSS page 207 Army and career reviewer", sources=sources,
                organizations=orgs, person_updates=people, research_attempts=attempts, affiliations=affs, claims=claims), decisions


if __name__ == "__main__":
    bundle,decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with DECISIONS.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("target_type", "target_id", "decision", "rationale", "reviewer", "decision_version"))
        writer.writerows(("candidate_match", cid, state, note, bundle["reviewer"], VERSION) for cid,state,note in decisions)
