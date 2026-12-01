"""Review page 121 exact Army hits and documented earlier education."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_ARCHIVE_SHA256, ARMY_BULK_MEMBER, ARMY_RECORD_LENGTH, _file_sha256,
)
from scripts.army_page_review import RESERVE, Case, build_exact_page
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1208-p121-opening-"
OUT = ROOT / "research/evidence-page121-opening_batch-1208_2026-12-01.json"
CSV = ROOT / "research/army_review_decisions_2026-12-01_batch1208_page121_opening.csv"
REVIEWER = "Before OSS: printed page 121, Army cards, and documented earlier education"
CASES = {
    10: Case("Joseph S Domino",192,"190341","474"),
    15: Case("Laurence L Donahue Jr.",192,"280942","992",
        extra="The one literal Army name also gives the middle initial and junior suffix. The September 1942 record predates the verified May 1943 student-code instruction."),
    16: Case("David C Donaldosn",192,"190543","992",alignment="name_conflict"),
    18: Case("Thomas F Donaldson",192,"170144","992"),
    19: Case("Franco Donato",192,"140441","072",occupation="Retail managers",image=171,
        extra="The sole literal Army name and nonshared field agree. The category does not identify the kind of retail trade, proprietor or employer."),
    23: Case("Thomas F Donelan",192,"121142","475",layout=RESERVE),
    24: Case("Ralph J Donenfeld",192,"190941","097",occupation="Managers and officials, not elsewhere classified",image=171,
        extra="One literal Army name matches J. and the nonshared field. A retrospective account mentions a Dayton store but does not date this individual's work before OSS."),
    29: Case("George J Donish",193,"040943","266",preserve_status="needs_identity_review",prior_attempts=1,
        extra="The neighboring original is visually and logically distinct; do not remove the existing duplicate-group review."),
    30: Case("Edward J Donlon",193,"171042","022"),
    33: Case("Lonnie L Donnell Jr.",193,"140442","775",occupation="Drillers, extraction of minerals and construction",image=175,
        extra="One literal Army name with matching middle initial and suffix. The broad group gives neither a specific mining or construction trade nor a named company; it does not establish employment by an oil company."),
    36: Case("Edward J Donnelly",193,"140242","105"),
    37: Case("John L Donnelly",193,"091242","992",layout=RESERVE,preserve_status="needs_identity_review",prior_attempts=1,
        extra="The two printed John L. Donnelly filings remain separate."),
    45: Case("Daniel R Donoskovic",193,"240343","992",
        extra="The one literal Army name and entry date and the index’s Pfc grade agree with the memorial biography. Do not use this pre-May student code as evidence of attendance."),
    46: Case("Frank J Donovan",193,"040942","992",layout=RESERVE),
}

LITERAL = {
    10:("DOMINO JOSEPH S",15,1), 15:("DONAHUE LAURENCE L JR",1,1), 16:("DONALDSON DAVID C",0,0),
    18:("DONALDSON THOMAS F",22,1), 19:("DONATO FRANCO",1,0), 23:("DONELAN THOMAS F",3,2),
    24:("DONENFELD RALPH J",1,1), 29:("DONISH GEORGE J",1,1), 30:("DONLON EDWARD J",6,2),
    33:("DONNELL LONNIE L JR",1,1), 36:("DONNELLY EDWARD J",66,25), 37:("DONNELLY JOHN L",174,5),
    45:("DONOSKOVIC DANIEL R",1,1), 46:("DONOVAN FRANK J",18,4),
}

HOLDS = {
    10:("One of 15 literal Army names gives S.; four do not state a middle marker. The exact field is not a second independent match to a locality or work record.",
        "Compare signed S. and dated wartime locality or posting before adopting an Army civilian category."),
    16:("The index prints Donaldosn and the exact-field Army candidate prints Donaldson. The surname letters could have been transposed, but no independent signed name or dated workplace establishes the variant. Do not publish or substitute it yet.",
        "Compare the original signed spelling and a separately corroborated unit or locality. Do not treat the student category as evidence of a school."),
    18:("One of 22 literal Army records gives F. and one gives no middle marker. Press discovery alone does not independently identify this person or establish a dated school.",
        "Verify signed F., earlier locality and earliest posting; look for a dated institutional roster rather than infer schooling from the record."),
    23:("Two of three literal Army records give F., including this exact-field reserve candidate. The duplicate initial is unresolved and no independent workshop or locality supports attaching an occupation.",
        "Compare signed name with a dated unit and separate locality or employer evidence before transferring a civilian category."),
    29:("Both originals print George J. Donish. The row 29 field agrees with one Army record, but row 28 lacks an independently verified link to it and neither signed dossier was seen. Keep the existing duplicate group and both identities distinct.",
        "Compare the two signed files; independently verify the Army candidate before assigning its public-service occupational group to either."),
    30:("Two of six literal Army names give J.; the exact field does not independently corroborate a location or bar record. A 1941 Milford report mentions James P. Donlon, not Edward J.",
        "Find full J., earliest posting and a separate dated bar or court record before assigning work."),
    36:("Twenty-five of 66 literal Army names give J. and three have no middle marker. None of the period press discovery proves a second matching identifier.",
        "Require full J. plus a second corroborating date, posting or locality independent of the exact field before adopting the Army category."),
    37:("Five of 174 literal Army names give L. and three have no middle marker. An exact field agrees for row 37, but there is a distinct row 38 and no independently verified locality or posting. Keep both original dossiers separate.",
        "Check the two signed dossiers and a second dated locality or service record. The December 1942 reserve record does not establish student status."),
    46:("Four of 18 literal Army names give J. and another omits the marker. The reserve entry was recorded before the verified May 1943 student-code instruction.",
        "Compare signed full J., dated reserve and first posting, and a matching locality or school; no schooling inferred from the code."),
}


def _candidate(db, item, hit, name, assessment):
    key, = db.execute("""SELECT candidate_match_id FROM candidate_matches WHERE person_id=?
      AND match_assessment=? AND json_extract(evidence_json,'$.source_record_id')=?
      AND json_extract(evidence_json,'$.bulk_record_ordinal')=? AND json_extract(evidence_json,'$.army_name')=?
    """, (item["person_id"],assessment,item["source_record_id"],hit["record_ordinal"],name)).fetchone()
    return key


def _confirm_dong_variants(army_file, ordinals):
    # Compare in memory; do not preserve any of the original Army record bytes.
    with army_file.open("rb") as fh:
        if _file_sha256(fh) != ARMY_BULK_ARCHIVE_SHA256:
            raise ValueError("Use the pinned Army ZIP for the two Wenly Dong records.")
        with ZipFile(fh) as archive, archive.open(ARMY_BULK_MEMBER) as entries:
            cards = []
            for ordinal in sorted(ordinals):
                entries.seek((ordinal-1)*ARMY_RECORD_LENGTH)
                cards.append(entries.read(ARMY_RECORD_LENGTH))
    a,b = cards
    if len(a) != len(b) or len(a) != ARMY_RECORD_LENGTH or sum(x != y for x,y in zip(a,b)) != 15:
        raise ValueError("The distinct Army versions must be re-adjudicated before assigning a role.")


def build(db, comparison, census, army_file, started, completed):
    if datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Review end must follow its beginning.")
    rows = {r["row"]:r for r in comparison["rows"] if r["page"]==121 and r["comparison_basis"]=="exact_eight_digit" and r["matches"]}
    if rows.keys() != CASES.keys() | {6,26,27,31}:
        raise ValueError("Check the complete exact-hit set.")
    for row,expected in ((6,"needs_identity_review"),(27,"documented_prewar_employer_found"),(31,"completed")):
        hold = db.execute("""SELECT p.research_status,max(a.sources_reviewed) FROM person_entities p
            JOIN research_attempts a USING(person_id) WHERE p.person_id=? GROUP BY p.person_id
        """,(rows[row]["person_id"],)).fetchone()
        if not hold or hold[0]!=expected or hold[1]<1:
            raise ValueError(f"Do not skip an unadjudicated prior review at 121/{row}.")
    for group, expected in (("b593-george-j-donish-rows-28-29",[28,29]),("b593-john-l-donnelly-rows-37-38",[37,38])):
        population = db.execute("""SELECT s.source_row_number FROM source_records s JOIN person_source_links USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE s.source_page=121 AND p.possible_duplicate_group=? ORDER BY 1
        """,(group,)).fetchall()
        if population != [(r,) for r in expected]:
            raise ValueError("Do not overwrite a changed duplicate review.")
    subset = dict(comparison,rows=[r for r in comparison['rows'] if (r['page'],r['row']) not in {(121,n) for n in (6,26,27,31)}])
    bundle, decisions = build_exact_page(db,comparison=subset,census=census,page=121,prefix=P,cases=CASES,
        reviewer=REVIEWER,access_date="2026-12-01",started=started,completed=completed,review_after_loc_discovery=True)
    for row,expected in LITERAL.items():
        item = rows[row]
        hit, = item["matches"]
        counts = census["counts_by_printed_row"][str(row)]
        if (sum(counts.values()),counts.get("middle_agrees",0)) != expected[1:]:
            raise ValueError(f"Recheck the name population at 121/{row}.")
        key = _candidate(db,item,hit,expected[0],"unreviewed")
        if row not in HOLDS:
            continue
        pid = item["person_id"]
        reason, follow = HOLDS[row]
        action = f"Box {CASES[row].box}: {follow}"
        if any(x["person_id"]==pid for x in bundle["affiliations"]):
            raise ValueError("Do not attach an occupation to a held identity.")
        update = dict(person_id=pid,identity_status="ambiguous",identity_evidence=reason,research_status="needs_identity_review",
                      manual_review_required=True,archival_review_priority="high",next_action=action)
        bundle["person_updates"] = [u for u in bundle["person_updates"] if u["person_id"]!=pid]+[update]
        attempt, = (a for a in bundle["research_attempts"] if a["person_id"]==pid)
        attempt.update(research_notes=reason,rejection_reasons=reason,next_action=action)
        decisions = [(k,"plausible",reason) if k==key else (k,d,n) for k,d,n in decisions]

    item = rows[26]
    hits = item["matches"]
    expected = ("name_agrees","251144","444","enlistment")
    if item["shared_identifier"] or len(hits)!=2 or any((h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],h["private_card_context"]["layout"])!=expected for h in hits):
        raise ValueError("Reinspect the two distinct Wenly Dong Army versions.")
    _confirm_dong_variants(army_file,[h["record_ordinal"] for h in hits])
    pid = item["person_id"]
    reason = "The two Army records agree on the unusual name, exact field, November 1944 entry date and civilian code, but are not identical copies. Preserve both, and do not treat them as independent evidence of a named employer or first OSS date. Kingman M. Dong is a separate filing."
    action = "Box 193: compare original Army versions and the signed earliest OSS appointment, then find a separate prewar employer or training record."
    for h in hits:
        decisions.append((_candidate(db,item,h,"DONG WENLY","unreviewed"),"plausible",reason))
    context = {26:("Wenly Dong",193,"in_progress",1,"ambiguous","needs_identity_review",None,reason,action,("army","tech"),[])}

    # Add independent documentary evidence; keep the 1943 numeric school code out.
    docs = [
        source(P+"ucol","https://www.colorado.edu/alumni/events/alumni-weekend/awards/previous-award-winners",
            "Previous Award Winners", "University of Colorado Boulder Alumni Association", "University of Colorado Boulder",None,
            "1966 alumni award roster, Nicholas Doman (Law ’35)",B),
        dict(source(P+"hungary","https://real-j.mtak.hu/28572/13/szazadok_2025_03_PDFA.pdf#page=136",
            "Sportemberek ellenállási mozgalma és az amerikai titkosszolgálat: A Dallam csoport Magyarországon",
            "Domokos Szokolay","Századok 159 no. 3; Hungarian Academy of Sciences Library repository","2025",
            "PDF images 135–136, notes 48 and 51–52 link Nicholas R. Doman to individually identified 1944–1945 OSS reporting",C),
            archival_identifier="RG 226, E 210, B 340, WN 13348/007 (cited by the study)"),
        source(P+"memorial","https://memorial.fieldsofhonor.com/case/31123-donoskovic-daniel-robert",
            "Daniel Robert Donoskovic",None,"Fields of Honor Foundation",None,
            "Biographical paragraph: three years at East Technical High School before March 24, 1943 enlistment at Fort Hayes", "D_correlative_or_secondary"),
    ]
    education = [
        dict(key=P+"law",canonical_name="University of Colorado Law School",historical_name="University of Colorado Law School",
            organization_type="law school",sector="academia_and_research",city="Boulder",state_or_region="Colorado",country="United States",
            normalization_notes="Academic unit identified by the alumni listing's Law ’35 designation; no school employment or specific degree title inferred."),
        dict(supplied_organization(db,"east-tech","0bdc8b02-5d3a-53a5-8855-baf6304ab505","East Technical High School"),key=P+"east-tech"),
    ]
    context[8] = ("Nicholas R Doman",192,"in_progress",1,"high_confidence","occupation_only_found",None,
        "The uncommon name in the alumni roster agrees with the printed index. An archive-based historical study identifies Nicholas R. Doman, the exact initialized name, as a 1944–1945 OSS officer and cites item-specific papers. No stronger identity claim is made from the Army no-hit comparison.",
        "Box 192: identify the first appointment and confirm a dated 1935–wartime bar, legal office or other earlier work. Do not infer employment from the law-school class.",("army",),[
        result("law","Law ’35","Law student; class of 1935","student","high",B,"Class year only; attendance dates unknown","documented_prewar",
            "The University of Colorado Boulder alumni roster lists Nicholas Doman in the law class of 1935.",
            "The class year predates OSS formation. The roster does not establish a specific degree, law firm, first duty date or employment by the university.",
            ("ucol",),("index","hungary"),location=("Boulder","Colorado","United States")),
    ])
    context[45] = ("Daniel R Donoskovic",193,"in_progress",1,"high_confidence","occupation_only_found",["Daniel Robert Donoskovic"],
        "The distinctive full surname and middle initial agree with the matching exact Army field. The independent memorial account supplies Robert, Pfc. and the same March 24, 1943 enlistment date. Its school account is retrospective and not a school register.",
        "Box 193: obtain the Cleveland school record and first OSS order, and check for any intervening civilian employment. Do not assign a school from Army category 992.",("army","tech"),[
        result("east-tech","East Technical High School","High-school student","student","medium","D_correlative_or_secondary",
            "Three years reported; before March 24, 1943 enlistment","temporal_relation_uncertain",
            "The memorial biography reports that Daniel R. Donoskovic attended East Technical High School for three years before his March 1943 Army enlistment.",
            "The Army card corroborates the enlistment day, not attendance. The first OSS assignment date and exact attendance years are unknown.",
            ("memorial",),("index","army","tech"),location=("Cleveland","Ohio","United States")),
    ])
    added = assemble(db,started,completed,docs,education,context,prefix=P,page=121,reviewer=REVIEWER)
    # assemble and build_exact_page use the same attempt-key naming, but the
    # documentary review for row 45 entirely replaces the Army-only attempt.
    dp = rows[45]["person_id"]
    bundle["person_updates"] = [u for u in bundle["person_updates"] if u["person_id"]!=dp]
    bundle["research_attempts"] = [a for a in bundle["research_attempts"] if a["person_id"]!=dp]
    for doc in added["sources"]:
        doc["access_date"] = "2026-12-01"
    for key in ("sources","affiliations","claims","person_updates","research_attempts"):
        bundle[key] += added[key]
    bundle["organizations"] = added["organizations"]
    return bundle, decisions


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","army-file"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions = build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                                 args.army_file,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with CSV.open("w",encoding="utf-8",newline="") as stream:
        writer = csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",key,d,n,REVIEWER,bundle["bundle_version"]) for key,d,n in decisions)
