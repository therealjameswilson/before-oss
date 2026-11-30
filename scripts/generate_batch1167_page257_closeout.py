"""Save the reviewed referrals remaining on page 257 without adopting namesakes."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1167-p257-close-"
OUT = ROOT / "research/evidence-page257-closeout_batch-1167_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
CASES = {
    5: ("Theodore Korolchuk",0,0,R,"Theodore and Ted Korolchuk, exact wartime records and interwar schooling or work",
        "Torkar's research places the exact name in an OSS office in Trieste in 1945. This is wartime liaison context only; no earlier occupation, effective OSS start date or prior unit is reported there.",
        "Trace the 1945 report to the signed file and obtain the earlier appointment and any civilian work history."),
    7: ("Lawrence Korpita",0,1,I,"Unnumbered second Lawrence Korpita, parallel printed row, earlier job and military candidates",
        "One literal Army name is known, but only the other original row contains the matching protected field. The unnumbered row cannot independently be assigned the Army work category.",
        "Pull both Box 417 folders and compare signed application, earlier locality and chronological duty; do not collapse the pair on a name match."),
    9: ("Edward M Kos",0,8,I,"Edward M. Kos, uninitialized name, separately spelled Kosek and wartime occupation",
        "Seven Army first-and-last-name candidates show different middle data; one lacks an initial. The different Kosek surname is not independent matching evidence.",
        "Compare the signed M., earlier locality and military or civilian assignment before selecting any Army record."),
    12: ("Joseph S Kosiczki",0,0,R,"Joseph S. Kosiczki, Joseph Kosiczki and orthographic alternatives; wartime references and directories",
        "No exact field match or literal Army name in the pinned file. Wartime names with similar surnames do not agree on the printed initialized name.",
        "Check the printed spelling against the signed dossier and branch; search prewar local sources using the full confirmed name."),
    13: ("Matthew V Koski",0,1,I,"Matthew V. Koski, Matt Koski and Koskie variants; census and wartime branches",
        "No exact field hit; the sole Army first/last match has different middle data. A census index candidate under Koskie and a Marine named Charles Matthew are not verified matches to V.",
        "Check the meaning of the printed field, full middle name and earlier locality before accepting a census or employer match."),
    14: ("Nelmi A Koski",0,0,R,"Nelmi A. Koski, Nelmi Koski, period school and employer search",
        "A bare later name index is a lead, not dated employment or corroboration of A. The literal Army name census returned no hit.",
        "Review the signed personnel application to identify the middle name, possible locality, schooling and their own earlier work."),
    17: ("Walter Kostecki",0,3,I,"Walter Kostecki and Walter Andrew Kostecki, contemporaneous press and Army leads",
        "The index provides no middle data. Three Army names and a specific biography of an Army physician cannot be assigned to this filing without corroboration; the biography does not establish this OSS link.",
        "Verify full given names, branch, locality and service dates before relying on a physician or local newspaper lead."),
    21: ("Raymond J Kotowski",1,1,I,"Raymond J. Kotowski, Raymond Kotowski and surname variants; unit and prewar career",
        "The exact protected field retrieved no Army card; a literal candidate agrees with J. but lacks a separately documented link. A published Raymond Charles with later Marine service is not the initialized candidate.",
        "Verify the original field type and full J.; check the unit and locality before assigning earlier occupation."),
    32: ("Mike M Kovacevich",1,3,I,"Mike M. Kovacevich, Mike Kovacevich and surname variants; wartime and Air Force records",
        "A 1949 Air Force periodical names a major under the exact initialized form, but that role is postwar and the printed short field is outside the strict matching rule. The literal Army census does not establish the same career.",
        "Request the signed earlier service history and determine the field type and exact branch before accepting an employer or assignment."),
    33: ("John Kovach",0,83,I,"John Kovach, possible Kovács/Kováč spellings and wartime directories",
        "No exact Army protected-field hit. Eighty-three literal Army candidates cannot be disambiguated from the uninitialized first and last name; named local wartime postings are not attributable.",
        "Get branch, full names, locality and at least one independent service or appointment record before considering a civilian employer."),
    34: ("Tibor C Kovach",0,1,I,"Tibor C. Kovach, Tibor Kovach and Kovách/Kovács variants; wartime archives",
        "The lone literal Army name differs in the middle initial. Historical writers with other initials or generic references to a Kovach cannot establish C. or an employer.",
        "Recover the signed full middle name and any alternate spelling or military appointment; seek dated earlier work in its documented locality."),
    37: ("John Koval",0,36,I,"John Koval, Koval spelling variants, local veterans and employers",
        "Thirty-six literal Army names without comparable index middle data. The Islip town war history records one John Koval's service, not this OSS identity. A different veteran's obituary names a postwar lumber company only.",
        "Check full given name, earlier locality and field or branch against multiple branches and namesakes; do not use a later employer."),
    40: ("Frank Kovalkevich",0,1,I,"Frank and F. Kovalkevich, Army protected field and Greek operational roster",
        "A compiled roster has F. Kovalkevich in OSS, not a pre-OSS job. A short-field comparison gave no padded result; the literal Army name by itself cannot be assigned.",
        "Compare original assignment roster and folder to the short field and recover an independently dated civilian or military history."),
    41: ("Peter Kowalchik",0,4,I,"Peter Kowalchik, Peter Kowalchyk and early US military or work sources",
        "Four exact first-and-last-name candidates lack comparable middle data in the unnumbered filing. No source linked the filing to a dated job or to the separately indexed Samuel Kowalchik.",
        "Request full names and locality; compare a signed dated workplace or posting before accepting any similarly named records."),
    43: ("Alvin F Kowalski",0,0,R,"Alvin F. Kowalski, Alvin Kowalski, period notices and military search",
        "Neither the literal Army name census nor variant directories yielded a dated candidate tied to F. Common surname and later notices do not identify a workplace.",
        "Check signed middle name, locality, branch and separately dated earlier work history."),
    46: ("Edward S Kozera",0,0,I,"Edward S. Kozera, Edward Kozera, wartime Pacific history and university archives",
        "The exact Army field and literal-name searches yielded no hit. The International Commission of Jurists memorial identifies a same-name wartime Pacific veteran, but does not connect him to this OSS field. Columbia teaching is described after his studies and service.",
        "Compare signed service dates, unit and printed field; obtain records of any civilian work or education before the initial OSS appointment."),
}
EXTRAS = {5:("torkar",),17:("physician",),21:("discharges",),32:("air-force",),
          37:("islip","koval"),40:("roster",),46:("kozera",)}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,257):
        raise ValueError("Use the pinned page 257 files.")
    compared={v["row"]:v for v in comparison["rows"] if v["page"]==257}
    for r in (12,13,21,33,40,46):
        kind="seven_digit_zero_padded_lead" if r==40 else "exact_eight_digit"
        if compared[r]["comparison_basis"]!=kind or compared[r]["matches"]:
            raise ValueError(f"Recheck the negative comparison at 257/{r}.")
    korpita=db.execute("""
        SELECT s.source_row_number,p.display_name,p.possible_duplicate_group,s.serial_number_normalized IS NOT NULL
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE source_page=257 AND source_row_number IN (6,7) ORDER BY 1
    """).fetchall()
    group="p257-lawrence-korpita-b618"
    if korpita!=[(6,"Lawrence Korpita",group,1),(7,"Lawrence Korpita",group,0)]:
        raise ValueError("Recheck both printed Korpita rows without displaying protected fields.")
    rows=db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=257 AND p.research_status='not_started' ORDER BY 1
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("Recheck the remaining page 257 cohort.")
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=257",
             archival_identifier="RG 226, Entry A1-224, Boxes 417–418",locator="Printed p. 257"),
        dict(army,key=P+"army",locator="Pinned literal name and bounded protected-field comparisons; no accepted employer"),
        source(P+"torkar","https://www.rutars.net/sr_01_stefan_rutar/sr_2400_kultzadeve/sr_2425_andkbnabor/sr_242524_ozvavmvslo/Torkar-Blaz.pdf#page=171",
               "Ozadje delovanja misij ameriške obveščevalne službe OSS v Sloveniji (1943–1945)","Blaž Torkar",
               "University of Primorska (public copy)","2010","PDF image 171, Theodore Korolchuk with OSS in Trieste",C),
        source(P+"physician","https://www.uavets.org/wp-content/uploads/UAV-Tribune-2015-Fall.pdf#page=8",
               "The 70th Anniversary of the End of World War II 1945–2015","Anna Osinska Krawczuk",
               "Ukrainian American Veterans Tribune","2015","Printed p. 8, Walter Andrew Kostecki's service; no link to this OSS filing",C),
        source(P+"discharges","https://www.lscgg.org/pdfs/Discharges_Part-1.pdf#page=155",
               "Military discharge index",None,"Lake County Genealogical Society","2024",
               "PDF image 155, Raymond Charles Kotowski; excluded by middle name and era",C),
        source(P+"air-force","https://www.safety.af.mil/Portals/71/documents/Magazines/FSM/1940s/194909%20-%20FlyingSafetyMagazine.pdf#page=28",
               "Cross Feed, Flying Safety","Mike M. Kovacevich","United States Air Force","1949-09",
               "PDF image 28, signed article in a postwar role only",B),
        source(P+"islip","https://worldwartwoveterans.org/wp-content/uploads/2021/11/Islip-Towns-World-War-Two-Effort-Part-4-of-4.pdf#page=152",
               "Islip Town’s World War II Effort",None,"Town of Islip (digital copy)",None,
               "Printed p. 748, separate John Koval military history, no link to OSS",C),
        source(P+"koval","https://www.legacy.com/us/obituaries/cantonrep/name/john-koval-obituary?id=12147890",
               "John Koval Jr. Obituary",None,"The Repository","2020",
               "Opening career paragraph, another same-name veteran with a postwar career only",C),
        source(P+"roster","https://ossog.info/personnel.html","Office of Strategic Services Operational Groups personnel",None,
               "OSS Operational Groups online roster",None,"Greek operational roster; F. Kovalkevich listed without civilian occupation",C),
        source(P+"kozera","https://www.icj.org/wp-content/uploads/2013/07/ICJ-Bulletin-23-1965-eng.pdf#page=49",
               "Death of Mr. Edward S. Kozera",None,"International Commission of Jurists","1965",
               "Bulletin 23, PDF image 49; WWII Pacific service and later civilian appointments",B),
    ]
    updates,attempts=[],[]
    for r,pid,name,box,prior in rows:
        expected,agree,total,status,query,why,follow=CASES[r]
        counts=census["counts_by_printed_row"][str(r)]
        if (name,counts.get("middle_agrees",0),sum(counts.values()),prior,box)!=(
            expected,agree,total,0,417 if r<=15 else 418
        ):
            raise ValueError(f"Recheck the original row and literal name census at 257/{r}.")
        urls=[d["stable_url"] for d in docs if d["key"] in {P+k for k in EXTRAS.get(r,())}]
        action=f"Box {box}: {follow}"
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",
            identity_evidence=why,research_status=status,manual_review_required=True,
            archival_review_priority="high" if status==I else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed 257/{r}, Box {box}; index, pinned Army census and discovery: {query}.",
            query_variant_type="archival_research_and_disambiguation",outcome="source_reviewed",
            sources_reviewed=2+len(urls),research_notes=why+(" Reviewed: "+"; ".join(urls)+"." if urls else ""),
            rejection_reasons=why,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS: p. 257 namesake and archival review",
                sources=[dict(d,access_date=DATE) for d in docs],person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
