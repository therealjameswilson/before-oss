"""Build reviewed Army and institutional evidence for printed index page 244."""
import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1154-p244-army-"
OUT = ROOT / "research/evidence-page244-army_batch-1154_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1154_page244.csv"
REVIEWER = "Before OSS evidence review: page 244 Army and institutional records"
ACCEPT, HOLD, REJECT = "accepted", "probable", "rejected"
IDENTITY, ARCHIVE, OCCUPATION = "needs_identity_review", "requires_archival_review", "occupation_only_found"
HIGH = "high_confidence"
NAVY = "https://www.naval-history.net/WW2UScasaaDB-USNbyNameK.htm"
NY = ("https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/"
      "27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/"
      "27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-k")
# Rows are from the pinned PDF, not a name-based merge. Dates and categories
# that were set aside are checked in the comparison but not public claims.
READS = {
    1: ("Raymond J Keenan","220542","261",2,5,HOLD,
        "Two Army entries share the indexed initial and a separate Navy casualty chronology also prints the same initialized name.",
        "Check the signed identifier and service branch before attaching the occupation or the Navy casualty account."),
    3: ("Amon A Keener","280344","527",0,0,REJECT,
        "The exact printed field retrieves a substantially different Army name. The printed given name and surname find no match in the corpus.",
        "Check Box 395 and the signed name and service field for a transcription discrepancy."),
    10: ("Heinz R Kehl","281042","609",1,1,ACCEPT,
        "The initialized name is the only given-name and surname hit in the Army corpus.",
        "Identify the meat-products workplace and date entry into OSS."),
    13: ("Robert R Kehoe","010942","101",0,16,REJECT,
        "The exact printed field retrieves a substantially different Army name. None of the sixteen surname and given-name matches has R. The existing completed profile is unchanged.",
        None),
    15: ("Fred J Keinath Jr.","060343","678",1,1,ACCEPT,
        "The fixed-width Army record independently agrees with both J. and Jr. as printed; this is the sole given-name and surname entry.",
        "Find the machine shop behind the recorded category and date its relation to his first OSS assignment."),
    16: ("Arthur F Keisling Jr.","061140","999",1,1,HOLD,
        "The Army entry has F. but omits the printed Jr. It gives no classifiable civilian occupation.",
        "Confirm that the record relates to the younger Keisling and request the signed occupation declaration."),
    19: ("Jesse C Keith","120343","717",2,9,HOLD,
        "Two Army entries agree on C. and one omits the initial. The matching printed field is not a substitute for second corroboration.",
        "Compare a dated Army unit or birth year before attaching the coded occupation."),
    21: ("George W Keleman","011244","048",1,1,ACCEPT,
        "The initialized name is unique in the Army surname and given-name review. The indexed Pfc grade is not assumed to be the Army entry grade.",
        "Find period directories or a signed application for the drafting workplace; establish the individual transfer date."),
    23: ("Ricahrd B Kellam","160743","022",0,0,REJECT,
        "The PDF actually prints Ricahrd. The exact protected field retrieves a substantively different name. Richard Boykin Kellam’s Army and legal biography does not itself bridge this index discrepancy.",
        "Obtain the original grade, name, protected field and orders from Box 396 before applying any legal or military biography."),
    25: ("Neal P Kelleher","130742","173",1,1,REJECT,
        "The exact field retrieves a different name. One name-only entry agrees with P. but is not linked to the indexed field.",
        "Compare the index field to Box 396 and check Neal P. with a separate military unit or transfer record."),
    27: ("Arnold R Keller","030439","999",1,3,HOLD,
        "Only a diagnostic zero-prefix interpretation of the shorter field matches. The field is not established as the same number, and the Army entry has no occupational category.",
        "Read the original signed field and check for an independently documented unit or branch before accepting this lead."),
    30: ("Clifford A Keller","210843","583",3,10,HOLD,
        "Three Army entries agree on A. The matching field needs independent corroboration before attributing the occupation.",
        "Compare birth year and unit records with the original Box 396 folder."),
    33: ("John M Keller","280543","527",10,205,HOLD,
        "Ten Army records share the initialized name, and fourteen more omit the middle. The matching field alone leaves the name collision unresolved.",
        "Request Box 396 and compare date and unit from the original service record against the Army entry."),
    36: ("Otto C Keller Jr.","130243","682",3,9,ACCEPT,
        "Three Army names share C.; only the exact nonshared field entry also explicitly gives Jr. An initial-only comparison would not have separated them.",
        "Find the foundry workplace and exact dates from the signed application or contemporary directory."),
    39: ("Clyde G Kelley","090743","736",2,22,HOLD,
        "Two Army entries agree on G. and four lack a middle initial. No second disambiguator was established.",
        "Check a documented unit or birth year before attaching the coded Army occupation."),
    41: ("Donald R Kelley","050942","475",4,62,HOLD,
        "Four records share R. and two lack a middle initial. The printed field alone does not seal the link.",
        "Compare birth year and prior Army assignment in Box 397 or an independent military roster."),
    44: ("Frederick L Kelley","190443","695",2,32,HOLD,
        "Two entries share L. and a third omits a middle initial. No employer is named by the Army code.",
        "Resolve the two initialized entries with an independent unit or original form before attaching the occupation."),
    46: ("John F Kelley","180241","337",31,343,HOLD,
        "The printed protected field is shared across index people; thirty-one Army records agree with F. The match cannot resolve a person or support merging records.",
        "Compare both indexed folders, service dates and branch. Keep the disputed field and namesake profiles separate."),
}
SUFFIX_EXPECTED = {
    "15": {"suffix_agrees":1,"both_agree":1},
    "16": {"suffix_absent":1},
    "36": {"suffix_absent":8,"suffix_agrees":1,"both_agree":1},
}
CATEGORIES = {
    10: (173,"Meat slaughtering or preparation of meat products"),
    15: (174,"Machine shop or related work, not elsewhere classified"),
    21: (171,"Draftsman"),
    36: (174,"Foundry work, not elsewhere classified"),
}
EXTRA = {
    2: ("Katherine Keene",HIGH,ARCHIVE,
        "The Schlesinger Library preserves Katherine M. Keene’s uniform and wartime intelligence booklet and identifies her as a member of the OSS in London. Her name and OSS service agree with the index, and her obituary independently documents the WAAC-to-OSS chronology. The index omits the middle initial; no public protected field is reproduced.",
        "Read her enlistment and training diaries in the Schlesinger papers and seek the Box 395 application to identify any employer or assignment between graduation and first OSS duty.",
        "Greenbelt News Review; Schlesinger WAC uniform and intelligence booklet", ("greenbelt","uniform","booklet")),
    6: ("Alexander W Keer",HIGH,"needs_temporal_review",
        "The compiled 507th Parachute Infantry roster agrees on the full initialized name, captain grade and protected officer field after removing the printed roster prefix. Timing before OSS is not demonstrated. The New York museum’s Alexander N. entry differs in initial and is not transferred.",
        "Seek the original unit roster and first OSS orders in Box 395 to sequence the roster entry, and look for a signed civilian occupation statement.",
        "507th Parachute Infantry roster; New York State Military Museum 1940 roll", ("507","ny")),
    12: ("Joseph C Kehoe","unresolved",IDENTITY,
         "A diagnostic zero-prefix check did not recover the shorter index field; two Army entries agree with C. and one omits an initial. Those are not verified identities.",
         "Check Box 396, full name, branch or original Army officer-field format before resolving the candidates.",None,()),
    29: ("Basil W Keller","unresolved",IDENTITY,
         "No exact field hit; the two Army entries sharing the printed given name and surname carry different middle initials.",
         "Verify spelling, protected field, and branch in the Box 396 folder before a broader search.",None,()),
    45: ("John H Kelley","unresolved",IDENTITY,
         "No exact field hit. Twenty-six Army entries have H. and thirteen omit the initial. The names alone cannot identify the indexed person.",
         "Begin with the Box 397 signed identifiers or an independent unit roster before reviewing namesake biographies.",None,()),
}


def materialize(db, comparison, census):
    expected = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != expected or (
        census["payload_sha256"],census["army_records_audited"]) != expected or census["source_page"] != 244:
        raise ValueError("Use the pinned Army corpus and page 244 census.")
    if census["suffix_counts_by_printed_row"] != SUFFIX_EXPECTED:
        raise ValueError("The verified suffix comparisons changed.")
    scans = {r["row"]:r for r in comparison["rows"] if r["page"]==244}
    if {n for n,r in scans.items() if r["matches"]} != set(READS) | {8}:
        raise ValueError("The set of nonempty page 244 comparisons changed.")
    index, army, technical, codebook = official()

    def doc(key,*args):
        return source(P+key,*args)

    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=244",locator="Printed p. 244; Boxes 395–397",
             archival_identifier="RG 226, Entry A1-224",rights_notes="Full protected fields not reproduced."),
        dict(army,key=P+"army",locator="Pinned ASNEF.FIN.DAT; dated record and occupation code. Protected fields omitted."),
        dict(technical,key=P+"tech",locator="PDF images 44–46; Army date and civilian occupation fields"),
        dict(codebook,key=P+"codes",locator="PDF images 171, 173–174; historical civilian occupation categories"),
        doc("greenbelt","https://www.greenbeltnewsreview.com/issues/GNR20140109.pdf","Katherine M. Keene",None,
            "Greenbelt News Review","2014-01-09","Printed p. 4, chronological obituary; education, enlistment and first documented OSS station",C),
        doc("uniform","https://schlesinger75radcliffe.org/objects/womens-army-corps-uniform-1943-1945",
            "Women’s Army Corps uniform, 1943–1945","Schlesinger Library","Harvard Radcliffe Institute",None,
            "Katherine M. Keene Papers, exhibited WAC uniform and service chronology",B),
        doc("booklet","https://schlesinger75radcliffe.org/objects/little-wooly-book-1944",
            "Little Wooly Book, or WWII secret intelligence book, 1944","Schlesinger Library","Harvard Radcliffe Institute",None,
            "Katherine M. Keene Papers, wartime booklet and attached OSS assignment context",B),
        doc("507","https://www.usairborne.be/Roster/ROSTER-507PIR.pdf","507th Parachute Infantry Regiment roster",None,
            "US Airborne WW2 historical project",None,"PDF image 26, regimental HQ entry; protected field omitted", "D_correlative_or_secondary"),
        doc("ny",NY,"27th Infantry Division World War Two Men Who Were Federalized in 1940: K",
            "New York State Military Museum and Veterans Research Center","New York State Division of Military and Naval Affairs",None,
            "Surname Keer, Alexander N. comparison only",A),
        doc("navy",NAVY,"U.S. Navy Casualties, World War II, by Name: K",None,"Naval-History.net",None,
            "Raymond J. Keenan entry; identity not applied", "D_correlative_or_secondary"),
        doc("kellam","https://www.washingtonpost.com/archive/local/1996/06/11/deaths/3dbb115c-d667-49e5-80b3-22501abe55f7/",
            "Deaths: Richard B. Kellam",None,"The Washington Post","1996-06-11",
            "Kellam obituary; comparison only, not linked to the index person",C),
    ]
    orgs = []
    for key, oid in (("uw","594f9bda-f97b-5210-9d92-b622487fbf34"),("waac","13cb93ac-0a5a-5267-8bc3-4a0c36294476")):
        fields = ("organization_id","canonical_name","historical_name","aliases_json","organization_type",
                  "sector","city","state_or_region","country","active_dates","normalization_notes")
        row, = db.execute(f"SELECT {','.join(fields)} FROM organizations WHERE organization_id=?",(oid,)).fetchall()
        org = dict(zip(fields,row))
        org["aliases"] = json.loads(org.pop("aliases_json"))
        orgs.append(dict(key=P+key,**org))
    affs, claims, updates, attempts, decisions = [], [], [], [], []
    for row in sorted(set(READS) | set(EXTRA)):
        sid, person, name, box, prior = db.execute("""
            SELECT r.source_record_id,p.person_id,p.display_name,r.box_number,p.research_status
            FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE source_page=244 AND source_row_number=?
        """,(row,)).fetchone()
        if box != (395 if row<=6 else 397 if row>=39 else 396):
            raise ValueError(f"Printed row {row} box changed.")
        index_ref = dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 244, row {row}, Box {box}")
        checked = ()
        disposition = None
        if row in READS:
            expected_name, raw_date, code, initial, total, disposition, detail, action = READS[row]
            item = scans[row]
            entry, = item["matches"]
            alignment = "name_conflict" if disposition==REJECT else "name_agrees"
            basis = "seven_digit_zero_padded_lead" if row==27 else "exact_eight_digit"
            count = census["counts_by_printed_row"][str(row)]
            if (entry["army_entry_date_code"],entry["civilian_occupation_code"],entry["name_alignment"]) != (
                raw_date,code,alignment
            ) or item["comparison_basis"]!=basis or item["shared_identifier"]!=(row==46) or (
                item["source_record_id"],item["person_id"],count.get("middle_agrees",0),sum(count.values())
            ) != (sid,person,initial,total):
                raise ValueError(f"Evidence comparison changed on row {row}.")
            candidate = db.execute("""
                SELECT candidate_match_id,evidence_json FROM candidate_matches WHERE person_id=?
                AND json_extract(evidence_json,'$.source_record_id')=?
                AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
            """,(person,sid,entry["record_ordinal"])).fetchone()
            if row!=27 and (candidate is None or json.loads(candidate[1])["name_alignment"]!=alignment):
                raise ValueError(f"Missing or mismatched durable candidate on row {row}.")
            note = ("The exact nonshared printed field agrees with this Army entry. " if disposition==ACCEPT else "") + detail
            if candidate:
                decisions.append((candidate[0],disposition,note))
            if row==13:
                if (name,prior)!=(expected_name,"completed"):
                    raise ValueError("Do not overwrite Robert Kehoe’s prior completed record.")
                continue
            query = "Pinned Army entry and full name census"
            if row in (1,23):
                checked = ("navy",) if row==1 else ("kellam",)
                query += "; Navy casualty list" if row==1 else "; Richard Boykin Kellam obituary search"
            identity = HIGH if disposition==ACCEPT else "unresolved" if disposition==REJECT else "probable"
            status = OCCUPATION if row in CATEGORIES else IDENTITY
        else:
            expected_name, identity, status, note, action, query, checked = EXTRA[row]
            if row in (12,29,45,6) and scans[row]["matches"]:
                raise ValueError(f"Unexpected Army field hit on row {row}.")
            query = "Pinned Army page-specific name census and field comparison" + (f"; {query}" if query else "")
        if name!=expected_name or prior!="not_started":
            raise ValueError(f"Printed name or prior state changed on row {row}.")

        def add(tag, role, statement, timing, refs, *, confidence="medium", quality=A, relation="unknown",
                org=None, as_found=None, observed=None, end_date=None, kind="occupation"):
            key = P+f"{row}-{tag}"
            visibility = "published" if confidence=="high" else "publish_qualified"
            affs.append(dict(key=key,person_id=person,relationship_type=relation,occupation=role,role_title=role,
                organization_key=P+org if org else None,organization_name_as_found=as_found,end_date=end_date,
                date_precision=observed,pre_oss_temporal_basis="documented_prewar" if confidence=="high" else "temporal_relation_uncertain",
                identity_confidence=identity,claim_confidence=confidence,source_quality=quality,
                publication_status=visibility,research_notes=timing))
            claims.append(dict(key=key+"-claim",person_id=person,affiliation_key=key,claim_type=kind,
                claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=note,match_notes=note,
                temporal_assessment=timing,claim_confidence=confidence,source_quality=quality,publication_status=visibility,
                sources=[index_ref,*refs]))

        if row in CATEGORIES:
            page,title = CATEGORIES[row]
            day = datetime.strptime(raw_date,"%d%m%y").date().isoformat()
            add("category",title,f"The Army entry dated {day} lists this civilian category: {title.lower()}.",
                "The entry date follows the creation of OSS, and the exact first OSS duty date is unverified. The category gives neither an employer nor the dates of the civilian work.",
                [dict(source_key=P+"army",locator_override=f"Dated Army record, {day}"),
                 dict(source_key=P+"tech",support_type="context_only"),
                 dict(source_key=P+"codes",locator_override=f"PDF image {page}, historical category {code[0]}-{code[1:]}")],
                observed=f"Recorded {day}; duration unknown")
        if row==2:
            add("uw","Student","Katherine Keene graduated from the University of Washington in 1940.",
                "Graduation in 1940 predates the 1943 enlistment and documented wartime OSS service. It is evidence of education, not employment.",
                [dict(source_key=P+"greenbelt"),dict(source_key=P+"booklet",support_type="context_only")],
                confidence="high",quality=C,relation="student",org="uw",as_found="University of Washington",
                end_date="1940",observed="Graduation year only; start unknown",kind="other_pre_oss_affiliation")
            add("waac","Women’s Army Auxiliary Corps member",
                "Keene enlisted in the Women’s Army Auxiliary Corps in 1943 and was working for OSS in England by November.",
                "The obituary dates and sequences the enlistment before the documented assignment. Schlesinger records her later Women’s Army Corps service. The exact training post, transfer date and immediately preceding duty are not established.",
                [dict(source_key=P+"greenbelt"),dict(source_key=P+"uniform"),dict(source_key=P+"booklet")],
                confidence="high",quality=B,relation="military_assignment",org="waac",as_found="U.S. Women’s Army Auxiliary Corps",
                observed="Enlistment in 1943; exact dates not established",kind="other_pre_oss_affiliation")
        updates.append(dict(person_id=person,identity_status=identity,identity_evidence=note,research_status=status,
                            archival_review_priority="high" if status in (IDENTITY,ARCHIVE) else "medium",
                            manual_review_required=True,next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=person,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=DATE+"T13:12:00-05:00",completed_at=DATE+"T13:17:30-05:00",
            query_text=f"Printed p. 244/{row}, Box {box}: {name}; {query}.",
            query_variant_type="exact_field_plus_name_and_archival_checks",
            outcome="candidate_rejected" if disposition==REJECT else "source_reviewed",
            sources_reviewed=(4 if row in CATEGORIES else 3 if row in scans else 1)+len(checked),
            candidate_sources_rejected=int(disposition==REJECT),research_notes=note,
            rejection_reasons=note if disposition in (HOLD,REJECT) else "No named employer or immediately prior duty established in this review.",
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=orgs,affiliations=affs,claims=claims,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        cli.add_argument("--"+flag,type=Path,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle,decisions=materialize(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,reason,REVIEWER,bundle["bundle_version"]) for cid,decision,reason in decisions)
