"""Review three exact roster links and one unresolved spelling/field discrepancy."""
import argparse
import csv
import hashlib
import json
import re
import sqlite3
import subprocess
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import DATE
from scripts.generate_batch1152_page242_katz import REVIEWER

P = "b1152-p242-greek-"
OUT = ROOT / "research/evidence-page242-greek_batch-1152_2026-11-30.json"
# Rebuild imports decision files in lexical order. Apply this after the page 242 Army pass.
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1152_page242_roster.csv"
ROSTER_URL = ("https://www.elia.org.gr/userfiles/pdf_archieve/"
              "1944%209-1544%20Date%20Estimated%2C%20OSS%20Missions%2C%20SOE%2C%20Train%20Sabotage%2C%20"
              "Katerini%2C%20Tsirmulas%2C%20226-99-45-5%20%28Admin%29.pdf")
ROSTER_SHA256 = "3c94975b41ac81d942fd85424089f7ae2e6aa3ab035fffc85155eebb0b42eb22"
KATSAROS, KATSIAS, KATSIKIS, KATSIKOS = 17, 18, 19, 20
ROWS = {
    17: ("84978c25-0504-56c1-80b1-3feacf165673", "George Katsaros", "needs_identity_review", 2, 16),
    18: ("3dac6e6f-0fd0-5218-b38f-ecd8a74b8b5a", "Alexander G Katsias", "not_started", 1, 16),
    19: ("7907cb36-a8c5-5441-bf3a-1026ad3675bc", "Constantinos Katsikis", "needs_identity_review", 2, 16),
    20: ("070dd793-579f-5c4e-9595-90ab1b7fe98e", "John G Katsikos", "not_started", 1, 17),
}
ARMY_CANDIDATE = "7a06afb2-2f79-5371-9c61-5f7254650814"
MATCH = {
    17: ("The archived OSS nominal roll agrees with the index on the protected field and supplies middle initial E. "
         "The exact Army entry independently carries E and the same first and last names. These bridges distinguish the candidate from other George Katsaros entries."),
    18: ("The original OSS nominal roll lists the exact initialized name, and its same-row protected field agrees with Box 393. "
         "The memorial register also identifies Alexander G. Katsias as a member of the Greek Operational Group."),
    19: ("The wartime roll has a plausible same-name entry, but agreement with the original indexed field could not be verified. "
         "The Army entry assigned by the exact printed field has a substantively different name and remains rejected."),
    20: ("The original OSS nominal roll and Box 393 agree on exact initialized name and on the independent protected field. "
         "The memorial register corroborates John G. Katsikos as a member of the Greek Operational Group."),
}
ACTION = {
    17:"Seek the Box 393 employment declaration or an independent directory and first OSS orders; the Army observation gives no venue or employer.",
    18:"Use the name and protected field to request Box 393 and cross-check 122nd Infantry Battalion transfer rolls. Seek a dated civilian work declaration.",
    19:"Compare the original Box 393 signed identifier and spelling against an independent pre-transfer roster or a clearer scan before linking any Army occupation.",
    20:"Request Box 393 and dated company transfer orders. Check independent identifiers before attaching a civilian directory entry lacking the indexed middle initial.",
}


def ocr(image, mode, digits=False):
    extra = ["-c", "tessedit_char_whitelist=0123456789"] if digits else []
    # Input is a locally rendered scan. Return only to the in-memory comparison; never print the field.
    result = subprocess.run(["tesseract","stdin","stdout","--psm",str(mode),*extra],input=image,capture_output=True)
    if result.returncode:
        raise ValueError("Could not compare the selected archival roster image")
    return result.stdout.decode()


def validate_scope(db, roster):
    with roster.open("rb") as stream:
        if hashlib.file_digest(stream,"sha256").hexdigest() != ROSTER_SHA256:
            raise ValueError("Use the checked ELIA archival copy")
    targets = db.execute("""
        SELECT r.source_row_number,r.box_number,p.person_id,p.display_name,p.research_status,
               p.research_attempt_number,r.serial_number_normalized
        FROM source_records r JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id)
        WHERE r.source_page=242 AND r.source_row_number BETWEEN 17 AND 20
    """).fetchall()
    if {t[:6] for t in targets} != {(r,393,p,n,s,k-1) for r,(p,n,s,k,_) in ROWS.items()}:
        raise ValueError("Review the four immutable Box 393 targets again")
    protected = {r:t for r,*_,t in targets}
    p16 = subprocess.check_output(["pdftoppm","-r","280","-gray","-f","16","-l","16","-png","-singlefile",str(roster)])
    lines = ocr(p16,6).splitlines()
    for r,pattern in ((17,r"George.{0,7}Kats"),(18,r"Alexander.{0,7}Kats")):
        if not any(re.search(pattern,line,re.I) and protected[r] in re.sub(r"\D","",line) for line in lines):
            raise ValueError(f"Could not reproduce the in-memory roster concordance for row {r}")
    p17 = subprocess.check_output(["pdftoppm","-r","300","-gray","-f","17","-l","17","-x","1145","-y","1125",
                                   "-W","479","-H","75","-png","-singlefile",str(roster)])
    if protected[20] != re.sub(r"\D","",ocr(p17,6,True)):
        raise ValueError("Could not reproduce the in-memory roster concordance for row 20")
    stored, = db.execute("SELECT evidence_json FROM candidate_matches WHERE candidate_match_id=? AND match_assessment='probable'",
                        (ARMY_CANDIDATE,)).fetchone()
    facts = json.loads(stored)
    if (facts["army_name"],facts["army_entry_date_code"],facts["civilian_occupation_code"]) != ("KATSAROS GEORGE E","071242","227"):
        raise ValueError("Recheck the pinned Army name/date/occupation facts")


def build():
    def src(tag,*args,**kw):
        return dict(source(P+tag,*args),**kw)

    index,army,tech,codes = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=242",
             locator="Printed p. 242, rows 17–20, Box 393",archival_identifier="RG 226, Entry A1-224, Box 393"),
        dict(army,key=P+"army",locator="Pinned ASNEF.FIN.DAT; exact George E. Katsaros entry dated December 7, 1942"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; historical interpretation of Army entry fields"),
        dict(codes,key=P+"codes",locator="PDF image 172, class 2-27; historical civilian occupation code"),
        src("roster",ROSTER_URL,"Roster of Officers and Men Who Entered Greece","Office of Strategic Services",
            "Hellenic Literary and Historical Archive (ELIA)",None,"Section VIII; PDF images 13, 16 and 17",
            A,archival_identifier="RG 226, Entry 99, Box 45, folder 5 (ELIA file label)",
            rights_notes="Archived scan checked; protected fields are not reproduced."),
        src("nps","https://www.nps.gov/articles/oss-in-action-the-mediterranean-and-european-theaters.htm",
            "OSS in Action: The Mediterranean and European Theaters","John Whiteclay Chambers II","National Park Service","2008",
            "Greek-American Operational Groups and note 238; recruitment background at unit level",B),
        src("mem-katsias","https://uswarmemorials.org/html/people_details.php?PeopleID=24713","Katsias, Alexander G.",
            "American War Memorials Overseas","American War Memorials Overseas",None,"Named biography and Greek Operational Group monument",B),
        src("mem-katsikos","https://uswarmemorials.org/html/people_details.php?PeopleID=24715","Katsikos, John G.",
            "American War Memorials Overseas","American War Memorials Overseas",None,"Named biography and Greek Operational Group monument",B),
    ]
    aff,claims,updates,attempts = [],[],[],[]

    def claim(r,tag,kind,msg,temporal,refs,confidence,quality=A,linked=False):
        pid,_,_,_,page = ROWS[r]
        visibility = {"high":"published", "medium":"publish_qualified", "low":"withheld_low_confidence"}[confidence]
        claims.append(dict(key=P+tag+"-claim",person_id=pid,affiliation_key=P+tag if linked else None,claim_type=kind,
                           claim_text=msg,evidence_paraphrase=msg,identity_match_assessment=MATCH[r],match_notes=MATCH[r],
                           temporal_assessment=temporal,claim_confidence=confidence,publication_status=visibility,source_quality=quality,
                           sources=[dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 242, row {r}, Box 393"),
                                    *[dict(source_key=P+t,support_type=s,locator_override=f"Section VIII, PDF image {page}" if t=="roster" else None)
                                      for t,s in refs]]))

    timing = ("The Army entry is dated December 7, 1942, after OSS was formally established. The form records a civilian category, "
              "not a named employer, work dates, or the individual's first OSS date.")
    aff.append(dict(key=P+"civilian-observation",person_id=ROWS[17][0],relationship_type="unknown",
                    role_title="Waiter, except in a private household",occupation="Waiter, except in a private household",
                    date_precision="Civilian category on the December 7, 1942 Army entry; duration unknown",
                    pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence="confirmed",claim_confidence="medium",
                    publication_status="publish_qualified",source_quality=A,research_notes=timing))
    claim(17,"civilian-observation","occupation",
          "The December 7, 1942 Army entry records the civilian occupation group of waiter, except in a private household.",
          timing,(("army","supports"),("codes","supports"),("tech","context_only"),("roster","context_only")),"medium",linked=True)
    for r,name,mem in ((18,"Alexander G. Katsias","mem-katsias"),(20,"John G. Katsikos","mem-katsikos")):
        claim(r,f"roster-{r}","identity",f"The wartime nominal roll names {name} in the Greek Operational Group roster.",
              "This records OSS service, not the preceding unit. The published unit history explains recruitment from the 122nd Infantry Battalion but no individual transfer order was found.",
              (("roster","supports"),(mem,"supports"),("nps","context_only")),"high")
    claim(19,"unresolved-name","identity",
          "A Constantinos S. Katsikis appears in the wartime roll; his match to the Box 393 row is not secure.",
          "The roster is wartime context only. Neither the unclear field nor the rejected Army result dates any work.",(("roster","supports"),("army","context_only")),"low")
    for r,(pid,name,_,attempt,page) in ROWS.items():
        status = {17:"occupation_only_found",18:"requires_archival_review",19:"needs_identity_review",20:"requires_archival_review"}[r]
        evidence = MATCH[r] if r!=19 else "The archived roster supplied a potential same-name lead, but no independent field or biographical detail confirms it. A conflicting Army candidate was rejected."
        variants = ["George E. Katsaros"] if r==17 else None
        updates.append(dict(person_id=pid,research_status=status,identity_status="probable" if r==19 else "confirmed",
                            identity_evidence=evidence,next_action=ACTION[r],name_variants=variants,
                            manual_review_required=True,archival_review_priority="medium" if r==17 else "high"))
        attempts.append(dict(key=P+f"review-{r}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=attempt,
                             started_at=DATE+"T12:04:35-05:00",completed_at=DATE+"T12:08:09-05:00",
                             query_text=f"Printed p. 242/{r}, Box 393, {name}; archived roster image {page}, name and protected field, and unit/occupation chronology.",
                             query_variant_type="archived_nominal_roll",outcome="source_reviewed",sources_reviewed=5 if r==17 else 3 if r==19 else 4,
                             research_notes=MATCH[r],rejection_reasons="The wartime roster does not itself establish the last civilian employer or individual transfer chronology.",
                             next_action=ACTION[r],research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(s,access_date=DATE) for s in docs],
                organizations=[],affiliations=aff,claims=claims,person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--roster",type=Path,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        validate_scope(db,args.roster)
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerow(("candidate_match",ARMY_CANDIDATE,"accepted",MATCH[17],REVIEWER,bundle["bundle_version"]))
