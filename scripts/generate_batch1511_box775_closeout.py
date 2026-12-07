"""Audit Box 775's Army fields and document the unresolved Nancy Thompson lead."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 775, "230/86/42/01", "2026-12-07", "b1511-box775-"
OUT = ROOT / f"research/evidence-box775-closeout_batch-1511_{DATE}.json"
OLD = (
    "evidence-page466-janet-f-thompson-to-theodore-j-thompson-review_batch-952_2026-10-28.json",
    "evidence-page467-william-j-thompson-to-ronald-h-thornley-review_batch-953_2026-10-28.json",
)
AMB, TEMP = "ambiguous", "needs_temporal_review"
PIN = {
    (466,37):("name_agrees","1941-03-04","475",ENTRY),
    (467,1):("name_agrees","1942-09-30","999",ENTRY),
    (467,3):("name_agrees","1942-07-20","002",RES),
}
HITS = {(466,28):34,(466,32):1,(466,33):3,(466,34):2,(466,36):2,(466,37):15,
        (466,40):19,(466,41):18,(466,45):8,(466,46):5,(467,2):10,(467,3):26,(467,8):2}
SATURATED = frozenset({(466,42),(466,43),(466,44),(467,1)})
OCCS = {
    (466,37):("Machinists","paul-a-thompson-machinist-b952","occupation-paul-a-thompson-b952"),
    (467,3):("Actors and actresses","army-occupation-row3-b953","occupation-row3-army-b953"),
}
NANCY = (
    "Obituaries and the Library of Congress finding aid document folklorist Nancy Sweezy's earlier art study "
    "and wartime OSS service. Her birth name matches this Box 775 filing, but historical sources also use Nancy "
    "Adams for her by 1944. The printed Nancy Thompson entry has no rank, protected identifier or branch/assignment "
    "to connect it to the folklorist. The wartime correspondence finding aid points to original folders, not "
    "a reviewed signed document linking her to Box 775. Keep this lead private and the index identity ambiguous."
)

# Display name, prior and new status, prior and new identity (unchanged), finding, next source.
ROWS = {
    (466,28):("Joseph E Thompson",ARCHIVE,ID,U,"Thirty-four literal leads do not select the initialized filing.","Obtain full signature, branch and a second corroborating identifier."),
    (466,29):("Lamont L Thompson",ARCHIVE,ARCHIVE,U,"No Army literal result or independent first appointment located for the indexed spelling.","Compare original signed name and earlier work history before widening to variants."),
    (466,30):("Laurence M Thompson",ARCHIVE,ARCHIVE,U,"Laurence/Lawrence variants do not supply an independently matched wartime role.","Check the signed spelling and employer history."),
    (466,31):("LeeRoy Thompson",ARCHIVE,ARCHIVE,U,"LeeRoy, Lee Roy and Leroy searches did not establish a cross-source identity.","Keep LeeRoy as printed and check signed name, suffix and first posting."),
    (466,32):("Marion D Thompson",ARCHIVE,ID,U,"One exact-token lead is insufficient without a second identifying detail.","Find a signed name and a chronology independent of that lead."),
    (466,33):("Mary E Thompson",ARCHIVE,ID,U,"Three literal leads do not identify Mary E or support work attributed to Mary A.","Check original initialized signature and earlier employment."),
    (466,34):("Mary A Thompson",ARCHIVE,ID,U,"Two literal leads do not link to this filing or the adjacent Mary E.","Check original initialized signature and earlier employment."),
    (466,35):("Nancy Thompson",ID,ID,AMB,NANCY,"Compare signed wartime correspondence in AFC 2017/001 box/folder 81/9 with the Box 775 personnel file. Check 81/10 for a signed title or date; verify dates and nature of any schooling or earlier work."),
    (466,36):("Opal P Thompson",ARCHIVE,ID,U,"Two exact-token leads do not supply independent wartime identifiers.","Verify original name and first appointment before attaching any occupation."),
    (466,37):("Paul A Thompson",OCC,OCC,H,None,"Check the actual machinist employer and his first duty assignment."),
    (466,38):("Pauline A Thompson",ARCHIVE,ARCHIVE,U,"No independently corroborated wartime identity or prior work; later directory entries are not evidence.","Seek the signed first appointment and prewar experience."),
    (466,39):("Phyllis A Thompson",ARCHIVE,ARCHIVE,U,"Later namesakes do not connect the indexed person to a wartime record.","Find the signed first appointment and earlier occupation."),
    (466,40):("Ralph Thompson",ARCHIVE,ID,U,"Nineteen literal candidates do not identify this uninitialized name.","Establish a full middle name and two corroborating wartime details."),
    (466,41):("Raymond L Thompson",ARCHIVE,ID,U,"The padded protected-field comparison missed. Eighteen literal cards do not resolve the filing or negate earlier source checks.","Verify the original protected field type and match two independent identity details."),
    (466,42):("Robert E Thompson",ARCHIVE,ID,U,"The literal probe saturated and supplies no individual selection.","Check a signed full name, service information and a second independent wartime detail."),
    (466,43):("Robert G Thompson",ARCHIVE,ID,U,"The literal probe saturated; no service or employer can be imported from a familiar biography.","Verify the full middle name and index-to-file link."),
    (466,44):("Robert J Thompson",ARCHIVE,ID,U,"The exact protected-field check missed and the literal probe saturated.","Verify whether the field is Army, another service, or transposed, without assuming a replacement value."),
    (466,45):("Russell D Thompson",ARCHIVE,ID,U,"Eight literal candidates lack an independent index bridge.","Obtain full signature and service chronology."),
    (466,46):("Theodore J Thompson",ARCHIVE,ID,U,"Five literal candidates are not an identified filing.","Verify two wartime identifiers before attaching an Army card."),
    (467,1):("William J Thompson",ARCHIVE,TEMP,H,None,"Find the first Army appointment and OSS transfer order; the card provides no usable civilian category."),
    (467,2):("William K Thompson",ARCHIVE,ID,U,"Ten literal candidates do not identify this filing; adjacent William J and T are not variants.","Use the signed name, first assignment and independent biographical identifiers."),
    (467,3):("William T Thompson",OCC,OCC,H,None,"Locate dated theatre, studio or other payroll evidence and distinguish reserve accession from active orders."),
    (467,4):("Adeline V Thoms",ARCHIVE,ARCHIVE,U,"No earlier appointment found under the printed spelling. Thoms is not automatically Thomas or Thomson.","Check signed full name and dated employment form."),
    (467,5):("Hans Peter A Thomsen",ARCHIVE,ARCHIVE,U,"Checks for the full name and Hans Peter/H P variants did not yield a corroborated wartime bridge.","Check original spelling, any nationality field and earlier assignment. Do not borrow a diplomat's identity."),
    (467,6):("Archibald G Thomson",ARCHIVE,ARCHIVE,U,"No sufficiently initialized military or civilian record connects this separate filing.","Obtain the full middle name and first appointment; keep Archibald R separate."),
    (467,7):("Archibald R Thomson",ARCHIVE,ARCHIVE,U,"No corroborated identity or earlier role; the adjacent Archibald G is a different filing.","Obtain the original signature, branch and first appointment."),
    (467,8):("George G Thomson",ARCHIVE,ID,U,"Two literal candidates are insufficient to connect an Army posting or employer to this indexed name.","Check the signed middle name and independent dated evidence."),
}


def army_note(pos):
    _, date, _, layout = PIN[pos]
    accession = "reserve accession, not activation" if layout == RES else "Army accession"
    occupation = (
        f"It lists the civilian category {OCCS[pos][0]}, not a dated job or named employer."
        if pos in OCCS else "It supplies no usable civilian occupation."
    )
    return (f"The exact nonshared protected field and name support the reviewed card. "
            f"It dates {accession} to {date}. {occupation} It does not establish the OSS transfer.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed) < datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(f) for f in OLD]
    idx, army, tech, codes = official()
    docs = [
        dict(idx, key=P+"index", stable_url=idx["stable_url"]+"#page=466",
             archival_identifier="RG 226, Entry A1-224, Box 775",
             locator="Printed p. 466 rows 28–46, p. 467 rows 1–8; visually checked."),
        dict(idx, key=P+"index467", stable_url=idx["stable_url"]+"#page=467",
             archival_identifier="RG 226, Entry A1-224, Box 775",
             locator="Printed p. 467 rows 1–8; visually checked."),
        dict(army, key=P+"army", locator="Box 775 exact, padded and bounded literal comparisons; protected fields withheld."),
        dict(tech, key=P+"tech", locator="Physical pp. 44–46; date in day–month–year order and Army card layout."),
        dict(codes, key=P+"codes", locator="Machinists (475), Actors and actresses (002), and no usable category (999)."),
        dict(prior_item(old, "sources", "nyt-nancy-sweezy-b952"), key=P+"nyt"),
        dict(prior_item(old, "sources", "guardian-nancy-sweezy-b952"), key=P+"guardian"),
        dict(source(P+"loc", "https://findingaids.loc.gov/exist_collections/ead3pdf/afc/2020/af020001.pdf#page=45",
             "Nancy Sweezy collection: finding aid", "American Folklife Center",
             "Library of Congress", None,
             "Printed p. 3, biographical note; p. 45, wartime letters (81/9) and OSS report (81/10).",
             B), archival_identifier="AFC 2017/001, box/folders 81/9–10"),
        source(P+"foster", "https://doi.org/10.4324/9781315149608",
             "Paul Marlor Sweezy (1910–2004), in The Routledge Handbook of Marxism and Post-Marxism",
             "John Bellamy Foster", "Routledge", "2020", "Printed p. 504; names Nancy Adams in the 1944 London account.", C),
        source(P+"nea", "https://www.arts.gov/honors/heritage/nancy-sweezy", "Nancy Sweezy", None,
             "National Endowment for the Arts", None, "Fellowship biography and interview; the folk arts career is postwar.", B),
    ]
    army_id, = db.execute(
        "SELECT organization_id FROM organizations WHERE canonical_name='United States Army' ORDER BY organization_id LIMIT 1",
    ).fetchone()
    orgs = [existing_org(db, P+"army-org", army_id)]
    b = None
    for page in (466,467):
        cases = {}
        for pos,(name,before,status,identity,match,follow) in ROWS.items():
            if pos[0] != page:
                continue
            _, row = pos
            match = match or army_note(pos)
            refs = ["army"]
            roles = []
            if pos in PIN:
                refs += ["tech", "codes"]
                _,date,_,layout = PIN[pos]
                role = "Army reserve accession; activation unknown" if layout == RES else "Army accession; first posting unknown"
                roles.append(result("army-org", "U.S. Army", role, "military_assignment", "medium", A,
                    "Army accession recorded to the day; first duty and civilian dates are not given", OPEN,
                    f"The concordant Army card records accession on {date}.", match, ("army", "tech"), start=date))
            if pos == (466,35):
                refs += ["loc", "nyt", "guardian", "foster", "nea"]
            n = (17 if row == 41 else 5) if page == 466 else 1
            cases[row] = (name, BOX, before, n, identity, status, None, match, f"Box 775: {follow}", refs, roles)
        part = assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                        reviewer="Before OSS: Box 775 protected-field, dated intake and manuscript finding-aid review")
        if b is None:
            b = part
        else:
            for table in ("affiliations","claims","person_updates","research_attempts"):
                b[table].extend(part[table])

    def amend(table, key, **values):
        b[table].append(dict(prior_item(old, table, key), **values))

    def review_claim(key, match, temporal, support, context=(), **values):
        amend("claims", key, evidence_excerpt=None, evidence_paraphrase=match, match_notes=match,
              identity_match_assessment=match, temporal_assessment=temporal,
              sources=[dict(source_key=P+k) for k in support]+[
                  dict(source_key=P+k, support_type="context_only") for k in context], **values)

    for pos,(label,affiliation,claim) in OCCS.items():
        match = army_note(pos)
        amend("affiliations", affiliation, role_title=label, relationship_type="unknown", start_date=None, end_date=None,
              pre_oss_temporal_basis=OPEN, date_precision="Category on accession; dates of actual work are unknown.",
              research_notes=match)
        review_claim(claim, match, "The card date is Army accession, not the end of civilian work or its relation to OSS.",
                     ("army","codes"), ("tech",), claim_text=match)
    for pos,key in (((466,37),"identity-paul-a-thompson-b952"),
                    ((467,1),"identity-row1-army-b953"), ((467,3),"identity-row3-army-b953")):
        review_claim(key, army_note(pos), "The Army entry date does not establish first duty or when OSS service began.",
                     ("index467" if pos[0] == 467 else "index","army"), ("tech",))
    review_claim("candidate-nancy-thompson-sweezy-b952", NANCY,
                 "The candidate studied art and has documented wartime OSS work, but the school's exact dates and the route into OSS "
                 "are not established. No affiliation is attributed to the unresolved index filing.",
                 ("index","nyt","loc","guardian"), ("foster","nea"))

    for pos,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        pg,row = pos
        name,_,_,_,match,_ = ROWS[pos]
        priority, = db.execute(
            "SELECT archival_review_priority FROM person_entities WHERE person_id=?", (u["person_id"],),
        ).fetchone()
        u["archival_review_priority"] = "high" if pos in {(466,28),(466,35),(466,41),(466,44),(467,1),(467,5)} else priority
        a.update(query_text=f'"{name}": Box 775 p. {pg}/{row}; original index, bounded Army comparisons and cited sources.',
                 query_variant_type="box775_documentary_review", rejection_reasons=match or army_note(pos))
        if pos == (466,35):
            # The profile exposes identity_evidence and next_action. Exact candidate
            # names and manuscript requests belong to the private lead and attempt.
            u["identity_evidence"] = (
                "A candidate agrees on the name and OSS service, but no signed wartime record or independent "
                "identifier links the candidate to this filing. No earlier affiliation is assigned."
            )
            u["next_action"] = "Compare signed wartime material with the original Box 775 personnel file before linking the candidate."
    verify_cohort(db,archive,box=BOX,location=LOCATION,
        printed={pos:PrintedRow(row[0],row[3]) for pos,row in ROWS.items()},pinned=PIN,literal=HITS,
        padded_misses=frozenset({(466,41)}),exact_misses=frozenset({(466,44)}),saturated=SATURATED)
    EvidenceBundle.model_validate(b)
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data = build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
