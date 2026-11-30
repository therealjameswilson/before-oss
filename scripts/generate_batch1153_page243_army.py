"""Adjudicate the page 243 Army matches; retain separate dated historical claims."""
import argparse
import csv
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1153-p243-army-"
OUT = ROOT / "research/evidence-page243-army_batch-1153_2026-11-30.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-30_batch1153_page243.csv"
REVIEWER = "Before OSS evidence review: page 243 Army and institutional records"
HIGH = "high_confidence"
ACCEPT = "accepted"
PROB = "probable"
REJECT = "rejected"
ARCHIVE = "requires_archival_review"
IDENTITY = "needs_identity_review"
OCCUPATION = "occupation_only_found"
# Immutable row name, Army entry date/code, same-middle and total given/surname counts,
# disposition, extra identity evidence, and targeted next archival action.
READS = {
    1: ("Minas C Kavallieros","1941-04-03","284",1,1,ACCEPT,OCCUPATION,
        "The Greek Group I nominal roster independently agrees with the initialized name.",
        "Find the workplace behind the janitor/sexton category and the exact Army unit or orders preceding OSS."),
    2: ("Walter J Kavanagh","1942-11-30","444",1,2,ACCEPT,OCCUPATION,
        "The other given/surname hit has a different middle initial; only the initialized entry agrees with the exact protected field.",
        "Identify the printing plant or newspaper, if any, that employed him and date first OSS duty."),
    5: ("James S Kavourhas","1942-10-19","226",1,1,ACCEPT,OCCUPATION,
        "The Greek Group IV roster independently agrees on full initialized name and the indexed technician grade.",
        "Find any kitchen employer from the civilian declaration. Seek the original individual transfer order rather than assuming his pre-OSS unit from group history."),
    8: ("Harry T Kawahara","1943-05-05","319",1,2,ACCEPT,OCCUPATION,
        "The other Army entry has a different initial; only the exact protected-field match has T.",
        "Verify the farm employer and exact dates. Do not transfer the career of another Kawahara on the strength of a similar name."),
    13: ("Mark T Kaye","1942-11-02","485",2,4,PROB,IDENTITY,
         "Two Army entries share the initialized name, another omits an initial, and another has a different one; the entry grade does not independently identify the later indexed grade.",
         "Verify the signed field and a second service detail before attaching the possible coded occupation. Do not merge same-initial entries."),
    16: ("Richard S Kaynor","1943-07-14","992",1,1,ACCEPT,OCCUPATION,
         "The American Field Service archive and the Yale Alumni Magazine provide distinct institutional leads under the same initialized name.",
         "Verify whether Yale graduation, reported AFS volunteering and Army service precede the exact first OSS date; the school behind the 1943 Army category is not named."),
    21: ("Susumu E Kazahaya","1941-07-21","001",1,1,ACCEPT,OCCUPATION,
         "The wartime Rohwer Outpost and the Military Intelligence Service Language School registry independently agree on the initialized name. The registry corroborates the protected field and OSS connection.",
         "Find the accounting employer and individual Camp Shelby assignment and transfer orders; do not infer the unit from another veteran’s unit."),
    35: ("Paul Keating","1944-05-18","992",0,14,PROB,IDENTITY,
         "Fourteen Army entries share the unsuffixed name and the index supplies no middle initial. The protected field is one lead, insufficient without an independent identifier.",
         "Find a verified middle name and unit or birth-year comparison in the original folder; withhold student status and institution."),
    36: ("Charles M Kebbe","1943-05-13","006",1,1,ACCEPT,"documented_prewar_employer_found",
         "Two 1942 trade notices independently identify Charles Kebbe as a radio producer; Radio Daily names his firm. Soley and Smithsonian connect this distinctive name and occupation to wartime OSS work.",
         "Read Box 395 to date the end of the radio job and the first OSS orders. The station carrying the program is not established as his employer."),
    37: ("Alexander F Keber","1942-01-14","781",0,0,REJECT,IDENTITY,
         "The exact printed field returns a substantially different Army name and no given/surname match appears elsewhere in the census. Reject that candidate, not the indexed person.",
         "Compare the signed name, field and sergeant grade in Box 395 and check plausible spellings separately."),
    40: ("Howard R Keck","1942-05-26","788",1,3,ACCEPT,OCCUPATION,
         "Two other given/surname entries have different initials. The Nixon Library and contemporary press identify Superior Oil's executive as Howard B. Keck, distinct from the exact R. match.",
         "Find the employer and particular warehousing or handling trade. Do not attach Superior Oil or any other employer to this profile without a direct source."),
    42: ("Lloyd T Keefe","1943-12-04","016",1,1,ACCEPT,OCCUPATION,
         "The initialized name is the only one in the Army name census.",
         "Check Army orders and period engineering directories for a firm, work location or position. The code records only a discipline."),
    43: ("Francis P Keegan","1943-12-20","992",0,13,REJECT,IDENTITY,
         "Only a zero-padded interpretation of a shorter field returned a hit, and the returned name materially differs. All thirteen same given/surname Army entries have other initials.",
         "Check the printed field and P. in the original folder. Do not add a leading zero to the source record or transfer the Army category."),
    46: ("Chester H Keenan","1941-02-21","999",1,2,ACCEPT,ARCHIVE,
         "Only the exact protected-field match agrees with H. Code 999 yields no reliable civilian work category.",
         "Locate the work and recruitment statements in Box 395; an unclassifiable Army code is not proof of unemployment."),
}

CATEGORIES = {
    "001": (170,"Accountant or auditor"),
    "016": (170,"Civil engineer"),
    "226": (172,"Cook, except in a private household"),
    "284": (172,"Janitor or sexton"),
    "319": (172,"Vegetable farm hand"),
    "444": (173,"Compositor or typesetter"),
    "788": (175,"Warehousing, storekeeping, handling, loading or unloading worker, not elsewhere classified"),
    "992": (304,"Student"),
}


def materialize(db, comparison, census):
    if (comparison["payload_sha256"], comparison["source_records_scanned"], census["payload_sha256"],
        census["army_records_audited"], census["source_page"]) != (
            ARMY_BULK_SHA256, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, ARMY_BULK_RECORDS, 243):
        raise ValueError("Use the pinned Army corpus and page 243 name census.")
    hits = {r["row"]: r for r in comparison["rows"] if r["page"] == 243 and r["matches"]}
    if set(hits) != set(READS):
        raise ValueError("The set of nonempty comparisons changed.")
    index, army, technical, codebook = official()

    def doc(key,*args,**extra):
        return dict(source(P+key,*args),**extra)

    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=243",locator="Printed p. 243; Boxes 394–395",
             archival_identifier="RG 226, Entry A1-224",rights_notes="Full protected fields not reproduced."),
        dict(army,key=P+"army",locator="Pinned Army Enlistment Records, ASNEF.FIN.DAT; dates and recorded occupation categories only"),
        dict(technical,key=P+"tech",locator="PDF images 44–46; Army entry date and civilian occupation fields"),
        dict(codebook,key=P+"codes",locator="PDF images 170, 172–175 and 304; historical civilian occupation categories"),
        doc("greek-1","https://ossog.info/balkans/greek_01.html","Greek Operational Group I","OSS Operational Groups veterans' project",
            "OSS Operational Groups history",None,"On-page personnel roster, Sgt. Minas C. Kavallieros",B),
        doc("greek-4","https://ossog.info/balkans/greek_04.html","Greek Operational Group IV","OSS Operational Groups veterans' project",
            "OSS Operational Groups history",None,"On-page personnel roster, T/4 James S. Kavourhas",B),
        doc("afs","https://the-afs-archive.org/files/item/Janus_2007.pdf","What AFS Meant in My Life","Richard S. Kaynor",
            "AFS International Archives and Communications, The Janus","2007-10","Richard S. Kaynor, ME 4, recollection and AFS memorial list; does not establish order relative to OSS",B),
        doc("yale","https://archives.yalealumnimagazine.com/issues/2007_11/inmemoriam149.html","Deaths, November/December 2007",
            "Yale Alumni Magazine","Yale Alumni Magazine","2007-11","Class of 1942, Richard S. Kaynor; class cohort only",B),
        doc("outpost","https://ddr.densho.org/ddr-densho-143-57-master-af9d489f86/","Rohwer Outpost, May 1, 1943",
            "Rohwer Outpost","Densho Digital Repository; courtesy of the Library of Congress","1943-05-01",
            "Printed p. 2, Guests: Servicemen, Kazahaya listed at Camp Shelby",C,archival_identifier="ddr-densho-143-57"),
        doc("java","https://javadc.org/media/document/java-advocate/JAVA-Advocate-Winter-2015.pdf",
            "OSS Detachment 101, China, Burma, India Theater","Ralph Yempuku","Japanese American Veterans Association, JAVA Advocate","2015",
            "Winter 2015 issue, printed pp. 6–7; Camp Shelby recruitment account and named trainees",B),
        doc("mis","https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf","Military Intelligence Service Language School Registry, 1941–46",
            None,"Japanese American Veterans Association",None,"Alphabetical Kazahaya, Sav44-02; protected field not reproduced",B),
        doc("radio","https://www.worldradiohistory.com/Archive-Radio-Daily/RD-1942/RD-1942-06.pdf","Feminine War Forum",
            None,"Radio Daily, World Radio History scan","1942-06-29","June 29 issue, Feminine War Forum notice; firm and radio duties",C),
        doc("broadcast","https://www.worldradiohistory.com/Archive-BC/BC-1942/1942-05-25-BC.pdf","For Women's Morale",
            None,"Broadcasting and Broadcast Advertising, World Radio History scan","1942-05-25","Printed p. 39; Charles Kebbe produces the WGY program",C),
        doc("soley","https://www.worldradiohistory.com/BOOKSHELF-ARH/History/Radio-Warfare-L-Soley-1989.pdf",
            "Radio Warfare: OSS and CIA Subversive Propaganda","Lawrence C. Soley","Praeger","1989","Printed pp. 127–128, pre-OSS radio work and staff identification",C),
        doc("white","https://www.smithsonianmag.com/history/allies-secret-weapons-against-nazis-woman-armed-microphone-script-lies-180988094/",
            "One of the Allies’ Secret Weapons Against the Nazis Was a 21-Year-Old Woman Armed With a Microphone and a Script of Lies",
            "April White","Smithsonian Magazine","2026-03","Kebbe identified as a radio producer with a civilian broadcasting career before Army service",B),
        doc("nixon","https://www.nixonlibrary.gov/index.php/finding-aids/pre-presidential-papers-richard-m-nixon-correspondence-series-320",
            "Pre-Presidential Papers of Richard M. Nixon: Correspondence (Series 320)",None,"Richard Nixon Presidential Library and Museum",None,
            "Alphabetical name file, Keck, Howard B.; different initial",A),
        doc("forbes","https://www.latimes.com/archives/la-xpm-1985-10-15-fi-16339-story.html",
            "The Forbes 400: Walton Tops List of Richest Americans",None,"Los Angeles Times","1985-10-15",
            "Listing for Howard Brighton Keck, Superior Oil; namesake exclusion only",C),
    ]
    organizations = [
        dict(key=P+"shelby",canonical_name="Camp Shelby",historical_name="Camp Shelby",organization_type="Army training installation",
             sector="military",state_or_region="Mississippi",country="United States",normalization_notes="Installation, not a specific assigned unit."),
        dict(key=P+"newsom",canonical_name="Earl Newsom & Company",historical_name="Earl Newsom & Co.",organization_type="public relations firm",
             sector="advertising_and_public_relations",country="United States",normalization_notes="Radio Daily names the firm. WGY broadcast the program; it is not identified as Kebbe’s employer."),
    ]
    plus = {1:("greek-1",),5:("greek-4",),16:("afs","yale"),21:("outpost","java","mis"),
            36:("radio","broadcast","soley","white"),40:("nixon","forbes")}
    affs, claims, updates, attempts, decisions = [], [], [], [], []
    for row,item in sorted(hits.items()):
        name, day, code, middle, total, decision, status, detail, action = READS[row]
        entry, = item["matches"]
        person = item["person_id"]
        alignment = "name_conflict" if decision==REJECT else "name_agrees"
        basis = "seven_digit_zero_padded_lead" if row==43 else "exact_eight_digit"
        if item["comparison_basis"] != basis or item["shared_identifier"] or (
            entry["name_alignment"], entry["army_entry_date_code"], entry["civilian_occupation_code"]
        ) != (alignment,datetime.fromisoformat(day).strftime("%d%m%y"),code):
            raise ValueError(f"Comparison evidence changed for printed row {row}.")
        names = census["counts_by_printed_row"][str(row)]
        if (names.get("middle_agrees",0),sum(names.values())) != (middle,total):
            raise ValueError(f"Name census changed for printed row {row}.")
        record = db.execute("""
            SELECT p.display_name,r.box_number,p.research_status
            FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE r.source_page=243 AND r.source_row_number=? AND r.source_record_id=? AND p.person_id=?
        """,(row,item["source_record_id"],person)).fetchone()
        box = 394 if row<=27 else 395
        if record != (name,box,"not_started"):
            raise ValueError(f"Index or prior status changed for printed row {row}.")
        candidate = db.execute("""
            SELECT candidate_match_id,evidence_json FROM candidate_matches
            WHERE person_id=? AND json_extract(evidence_json,'$.source_record_id')=?
              AND json_extract(evidence_json,'$.bulk_record_ordinal')=?
        """,(person,item["source_record_id"],entry["record_ordinal"])).fetchone()
        if row!=43 and (candidate is None or json.loads(candidate[1])["name_alignment"]!=alignment):
            raise ValueError(f"Durable Army candidate changed for printed row {row}.")
        identity = HIGH if decision==ACCEPT else PROB if decision==PROB else "unresolved"
        note = (("The exact nonshared protected field and initialized name agree in the index and Army record. " if decision==ACCEPT else "")+detail)
        index_ref = dict(source_key=P+"index",support_type="context_only",locator_override=f"Printed p. 243, row {row}, Box {box}")
        army_ref = dict(source_key=P+"army",locator_override=f"Corroborated dated entry, {day}")

        def add(tag, statement, timing, role, confidence, quality, refs, *, relation="unknown", org=None,
                as_found=None, observed=None, temporal="documented_prewar", kind="occupation"):
            key = P+f"{row}-{tag}"
            visibility = "published" if confidence=="high" else "publish_qualified"
            affs.append(dict(key=key,person_id=person,relationship_type=relation,occupation=role,role_title=role,
                             organization_key=P+org if org else None,organization_name_as_found=as_found,
                             employer_name_status="named" if relation=="employment" else None,
                             date_precision=observed,pre_oss_temporal_basis=temporal,identity_confidence=identity,
                             claim_confidence=confidence,source_quality=quality,publication_status=visibility,research_notes=timing))
            claims.append(dict(key=key+"-claim",person_id=person,affiliation_key=key,claim_type=kind,
                               claim_text=statement,evidence_paraphrase=statement,identity_match_assessment=note,match_notes=note,
                               temporal_assessment=timing,claim_confidence=confidence,source_quality=quality,publication_status=visibility,
                               sources=[index_ref,*refs]))

        if status==OCCUPATION:
            page, title = CATEGORIES[code]
            early = day<"1942-06-13"
            temporal = "This field predates the formal creation of OSS." if early else "The date falls after OSS was established; first personal OSS duty is not established."
            add("category",f"The Army entry dated {day} lists the civilian category: {title.lower()}.",
                temporal+" The field does not identify an employer, institution, or how long the work or studies lasted."
                +(" The Yale class year does not identify the school behind this entry." if row==16 else ""),
                title,"high" if early else "medium",A,
                [army_ref,dict(source_key=P+"tech",support_type="context_only"),
                 dict(source_key=P+"codes",locator_override=f"PDF image {page}, historical category {code[0]}-{code[1:]}"),
                 *[dict(source_key=P+s,support_type="context_only") for s in plus.get(row,())]],
                relation="student" if code=="992" else "unknown",observed=f"Recorded {day}; duration unknown",
                temporal="documented_prewar" if early else "temporal_relation_uncertain")
        if row==21:
            add("shelby","A May 1943 notice lists Kazahaya at Camp Shelby; his cohort was later recruited for OSS there.",
                "The wartime notice dates his presence before Yempuku's reported late-1943 recruitment. The exact unit, transfer date and uninterrupted posting are unverified.",
                "Army serviceman at Camp Shelby","high",C,
                [dict(source_key=P+"outpost"),dict(source_key=P+"java"),dict(source_key=P+"mis",support_type="context_only")],
                relation="military_assignment",org="shelby",as_found="Camp Shelby",observed="Listed at Camp Shelby in May 1943",
                kind="other_pre_oss_affiliation")
        if row==36:
            add("newsom","Charles Kebbe worked for Earl Newsom & Co. as a radio producer and was directing a WGY broadcast in 1942.",
                "The June 1942 notice names his firm and duties before the May 1943 Army entry. Soley places radio directing before OSS. No source reviewed dates the end of this particular engagement.",
                "Radio producer and director","high",C,
                [dict(source_key=P+"radio"),dict(source_key=P+"broadcast"),dict(source_key=P+"soley"),dict(source_key=P+"white",support_type="context_only"),
                 dict(army_ref,support_type="context_only")],
                relation="employment",org="newsom",as_found="Earl Newsom & Co.",observed="Contemporary notices in May and June 1942",
                kind="other_pre_oss_affiliation")
        if candidate is not None:
            decisions.append((candidate[0],decision,note))
        updates.append(dict(person_id=person,identity_status=identity,identity_evidence=note,research_status=status,
                            archival_review_priority="high" if status in (IDENTITY,ARCHIVE) else "medium",
                            manual_review_required=True,next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=person,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T12:34:30-05:00",completed_at=DATE+"T12:40:15-05:00",
                             query_text=f"Printed p. 243/{row}, Box {box}: {name}; Army field comparison and full given/surname census"
                                        +(f"; institutional or trade checks: {', '.join(plus[row])}." if row in plus else "."),
                             query_variant_type="exact_field_plus_name_and_archival_checks",outcome="candidate_rejected" if decision==REJECT else "source_reviewed",
                             sources_reviewed=(4 if status==OCCUPATION else 3)+len(plus.get(row,())),
                             candidate_sources_rejected=int(decision==REJECT),research_notes=note,
                             rejection_reasons=detail if decision!=ACCEPT else "No exact first OSS transfer established; coded occupations are not employers.",
                             next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[dict(d,access_date=DATE) for d in docs],
                organizations=organizations,affiliations=affs,claims=claims,person_updates=updates,research_attempts=attempts),decisions


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        cli.add_argument("--"+flag,type=Path,required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle, decisions = materialize(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer = csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,decision,reason,REVIEWER,bundle["bundle_version"]) for cid,decision,reason in decisions)
