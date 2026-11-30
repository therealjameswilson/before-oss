"""Save the first six independently evaluated page 236 outcomes."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import DATE

P = "b1146-p236-opening-"
REV = "Before OSS page 236 opening reviewer"
OUT = ROOT / "research/evidence-page236-opening_batch-1146_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1146_page236_opening.csv"
L = "666308ee-6c26-5dfb-9678-04f401b2ae20"
SUPERSEDED_DECISION_NOTES = {
    10: "The exact field and initials agree in a February 21, 1942 Army entry. The identical printed name on the adjacent line has another field and a different Army date and occupation code; the unnumbered name in Box 382 supplies no corroboration. Hold the civilian category pending a second identifier for the common name.",
    11: "The different exact field and initials agree in a June 5, 1942 Army entry, with an occupation code different from row 10. The same initials do not collapse the two candidates, and the unnumbered Box 382 line does not select one. No role is assigned to the common name pending a second link.",
}

ROWS = (
    (5,381,"2e41d692-8106-5c95-9aa6-f474db223c43","99e26f16-b250-5ef4-8a42-2b656c2a38f5","probable","needs_temporal_review",
     "James H Jones; compare the indexed field and name, 17 October 1945 Army date, other Jones entries, and NARA agency chronology",
     "The protected field and initialed name agree, but the Army observation dates to October 17, 1945, after OSS closed. This is one strong match field for a common name. Neither a prior occupation nor a previously unrecorded earlier Army entry is established.",
     "Obtain the signed H. name, dated pre-October appointment, and original entry or reenlistment paperwork. Do not back-project the October category.",("army","tech","history")),
    (7,381,"82428159-49c4-5612-ae74-68120a9e9521","991e2759-299a-5fb5-b4a7-7ee1ffba6228","probable","needs_temporal_review",
     "John A Jones; compare the exact indexed field, initials, February 1946 Army date, and personnel series chronology",
     "The exact nonshared field supports the initialed name comparison, but February 11, 1946 is after OSS's abolition. The record does not establish whether this Army entry followed earlier service, nor that the listed civilian category predates OSS.",
     "Find the signed full name and original dates of appointment, service, and prior work; determine whether the file covers OSS or a successor.",("army","tech","history")),
    (10,381,"304ae5b0-fc49-5b45-95e6-19d6a2a3822e","45e67ca4-3086-5453-9320-ada3c5fd7367","probable","needs_identity_review",
     "John H Jones row 10; separate exact nonshared field and February 1942 Army observation; compare adjacent row 11",
     "The exact field and initials agree in a February 21, 1942 Army entry. The identical printed name on the adjacent line has another field and a different Army date and occupation code. The unnumbered H.-initial Jones in Box 382 is Robert, not John. Hold the civilian category pending a second identifier for the common name.",
     "Verify the full H. expansion, recruitment locality and a second independent identifier for row 10. Do not borrow row 11's evidence.",("army","tech")),
    (11,381,"602bf526-4db0-5085-9d06-e71db905cadd","f6d9f669-e0ca-5f50-a83b-0ced210de964","probable","needs_identity_review",
     "John H Jones row 11; separate exact nonshared field and June 1942 Army observation; compare adjacent numbered row 10",
     "The different exact field and initials agree in a June 5, 1942 Army entry, with an occupation code different from row 10. The identical indexed names do not collapse the two candidates. No role is assigned to the common name pending a second link.",
     "Read the dated employer or workplace and signed H. name on the row 11 file; compare but do not conflate row 10.",("army","tech")),
    (15,382,L,"0d297c7e-65e0-5c10-babc-3c123b5359d3","high_confidence","occupation_only_found",
     "Leander P Jones; exact protected field, initialed-name match, cross-page uniqueness, January 1941 Army date and civilian code 170",
     "The exact nonshared eight-character field and distinctive Leander P. Jones name agree in the index and Army record. The January 27, 1941 record predates OSS and gives the civilian category sales clerk; neither record names a shop. The other Leander-name military leads supply no link.",
     "Find the sales employer and dated duties in the appointment or prior-work statement and confirm whether a military assignment intervened.",("army","tech","codes","history")),
    (46,383,"5fcb223b-a6ee-5b9d-a128-2ca2a4a90422",None,"ambiguous","needs_identity_review",
     "Milo G Jonovich; Milo Jonovich and Milo Jonovic variants; period railroad contracting and western mining index discovery",
     "The 1917 Alaska Railroad Record names a Milo Jonovich awarded a contract for ties without giving a middle initial or OSS link. A Colorado School of Mines index identifies a Milo Jonovich worksite record in 1942 but also omits the initial. The OSS index supplies no grade or protected field. The two sightings are not merged or assigned as prior work.",
     "Find the signed G. name, hiring date and locality in Box 383 before comparing the original railroad contract or 1940s employment record.",("railroad","mines")),
)


def build():
    index, army, tech, codes = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 381–383",
             locator="Printed p. 236; separate names and per-case row locators"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; separate exact comparisons of the printed fields"),
        dict(tech,key=P+"tech",access_date=DATE,locator="Physical pp. 44–46; Army date and civilian occupation fields"),
        dict(codes,key=P+"codes",access_date=DATE,locator="Physical p. 171; civilian category 1-70"),
        dict(source(P+"history","https://www.archives.gov/research/guide-fed-records/groups/226.html",
                    "Records of the Office of Strategic Services [OSS]","National Archives and Records Administration",
                    "National Archives and Records Administration",None,"RG 226.1, history and dates of the organization",A),access_date=DATE),
        dict(source(P+"railroad","https://library.alaska.gov/hist/hist_docs/docs/asl_ANCH_3-1_Alaska_Railroad_Record_1917.pdf",
                    "Alaska Railroad Record","Alaskan Engineering Commission","Alaska State Library", "1917",
                    "Volume I, no. 17, printed p. 139; Anchorage Division, week ending February 24, maintenance of way",A),access_date=DATE),
        dict(source(P+"mines","https://inside.mines.edu/UserFiles/File/library/PDF/Archive/US-NV-IndexMine.pdf",
                    "Nevada Mine Accident Index",None,"Colorado School of Mines Library",None,
                    "Alphabetical entry under Jonovich for August 15, 1942, referring to original 1943/44 printed p. 58; identity unverified",B),access_date=DATE),
    ]
    people, attempts, decisions = [], [], []
    for row,box,pid,cid,ident,status,query,note,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,
                           archival_review_priority="medium" if ident=="high_confidence" else "high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T08:00:00-05:00",completed_at=DATE+"T08:05:00-05:00",
                             query_text=f"Printed p. 236/{row}, Box {box}. {query}.",query_variant_type="individual_case_review",
                             outcome="source_reviewed",sources_reviewed=1+len(refs),
                             research_notes=note+" Consulted: "+", ".join(P+ref for ref in ("index",*refs))+".",
                             rejection_reasons=note,next_action=action,
                             research_agent_version=P+("v2" if row in SUPERSEDED_DECISION_NOTES else "v1")))
        if cid:
            if row in SUPERSEDED_DECISION_NOTES:
                decisions.append((cid,"probable",SUPERSEDED_DECISION_NOTES[row],P+"v1"))
            decisions.append((cid,"accepted" if ident=="high_confidence" else "probable",note,
                              P+("v2" if row in SUPERSEDED_DECISION_NOTES else "v1")))
    key = P+"leander-sales-clerk"
    match = people[4]["identity_evidence"]
    date_note = "Army entry dated January 27, 1941, before OSS existed; observation date is neither a job start nor proof of the final job before military service. The record supplies no employer."
    sentence = "Leander P. Jones's Army entry of January 27, 1941 records a civilian sales clerk category."
    affiliation = dict(key=key,person_id=L,occupation="Sales clerk",role_title="Sales clerk",relationship_type="unknown",
                       start_date="1941-01-27",date_precision="Army entry observation, not the start of a job",
                       pre_oss_temporal_basis="documented_prewar",identity_confidence="high_confidence",claim_confidence="high",
                       source_quality=A,publication_status="published",research_notes=date_note)
    claim = dict(key=key+"-claim",person_id=L,affiliation_key=key,claim_type="occupation",claim_text=sentence,
                 evidence_paraphrase=sentence,identity_match_assessment=match,temporal_assessment=date_note,
                 match_notes=match,claim_confidence="high",source_quality=A,publication_status="published",
                 sources=[dict(source_key=P+"index",support_type="context_only",locator_override="Printed p. 236/15, Box 382"),
                          dict(source_key=P+"army",locator_override="Army entry dated 1941-01-27; protected field omitted"),
                          dict(source_key=P+"codes",locator_override="Physical p. 171, civilian 1-70, sales clerks")])
    return dict(bundle_version=P+"v2",reviewer=REV,sources=sources,
                person_updates=people,research_attempts=attempts,affiliations=[affiliation],claims=[claim]), decisions


if __name__ == "__main__":
    bundle, decisions = build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        for cid, decision, note, version in decisions:
            writer.writerow(("candidate_match",cid,decision,note,REV,version))
