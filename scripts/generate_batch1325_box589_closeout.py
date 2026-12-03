"""Recheck Box 589 and keep Gardner Patterson's reconstructed career conditional."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX, LOC = "2026-12-03", 589, "230/86/38/03"
OUT = ROOT / f"research/evidence-box589-closeout_batch-1325_{DATE}.json"
PRIOR = ROOT / "research/evidence-page359-paterson-patterson-review_batch-738_2026-10-04.json"
GARDNER, JERE, ARCHIMEDES, JOSEPH=35941,35946,36009,36010
U,H,PROB = "unresolved","high_confidence","probable"
TREASURY=("https://fraser.stlouisfed.org/archival-collection/diaries-henry-morgenthau-jr-6880/"
          "volume-799-635383/fulltext")
HARVARD="https://www.thecrimson.com/article/1939/6/2/43-men-awarded-fellowships-for-graduate/"
FRUS="https://history.state.gov/historicaldocuments/frus1945v08/d194"
PRESIDENCY=("https://www.presidency.ucsb.edu/documents/united-states-international-trade-commission-"
           "nomination-gardner-patterson-be-member")
UCF="https://library.ucf.edu/news/special-collections-university-archives-materials-vietnam-war-documentary/"
MATCH_GARDNER=("The exact nonshared Army card and name agree with the indexed private. Its birth year and "
               "Iowa nativity agree with the economist's federal biography, so the earlier rejection of "
               "that candidate was too strong. The Army, Treasury, and Navy sequence is not bridged by orders.")
CASES={
    35938:("Alexander R Patterson","Pfc",H,"The exact nonshared Army card dates April 1943 and a guards and watchmen category. It names no civilian guarding site or employer.",
           "Find a signed work history and the first Army and OSS assignment dates.",()),
    35939:("Analee F Patterson","P-1",U,"The indexed Analee spelling and P-1 grade do not identify an appointing office. Annalee or other initial variants supplied no wartime bridge.",
           "Get the signed civilian appointment and preceding employer.",()),
    35940:("Benjamin F Patterson",None,U,"The name and initial are shared with numerous people, and the ungraded filing does not bridge any earlier military or workplace candidate.",
           "Obtain the signed full name, first assignment, and earlier employment history.",()),
    GARDNER:("Gardner Patterson","Pvt",H,MATCH_GARDNER,
             "Find a signed 1944 Army-to-Treasury detail, Navy commission record or first OSS orders. Do not count the economist's posts as verified for this filing.",
             ("birth-code","nomination","crimson","treasury-letter","frus")),
    35942:("Harry M Patterson","Pfc",U,"The exact Army comparison is empty. Neither the indexed grade nor common name establishes a particular wartime Army or civilian candidate.",
           "Find original enlistment, unit and earlier workplace.",()),
    35943:("James L Patterson","Pfc",H,"The exact nonshared Army card dates January 1944 and the student category. It does not specify the institution, degree or earlier civilian job.",
           "Identify the school and first Army/OSS appointment; do not treat study as employment.",()),
    35944:("James P Patterson",None,H,"The exact nonshared Army card is dated January 1946, after OSS ended. It identifies no earlier service, and its civilian category is not projected backward.",
           "Find World War II personnel orders and independent records of earlier work.",()),
    35945:("James T Patterson","Maj",U,"Name and grade do not independently link the major to another same-name official, writer, or military officer.",
           "Use signed commission, full name and earlier unit to distinguish the candidates.",()),
    JERE:("Jere W Patterson",None,H,"Both exact Army rows repeat the same November 1944 date and residual professional category; they are not two independent confirmations. The 1948 trade press dates a career move, not the start of earlier Parker Pen work or its relation to OSS.",
          "Find a pre-OSS payroll or staff directory and joined-service chronology. Do not assume the undated earlier trade role is pre-OSS.",("trade",)),
    36001:("John B Patterson","Capt",U,"The note reads also AS, without a complete alias. The padded Army comparison is empty and no earlier branch or job is established.",
           "Recover the complete note and signed commission and predecessor assignment.",()),
    36002:("Joseph A Patterson","M/Sgt",H,"The exact nonshared Army card dates January 1943 and a stock-clerks category; it identifies no store, factory or earlier military unit.",
           "Find the actual employer and first duty or transfer orders.",()),
    36003:("Maureen L Patterson","P-1",U,"The P-1 grade and the name do not safely link modern or historical candidate records to this appointment.",
           "Obtain signed civilian papers with date and earlier employer.",()),
    36004:("Peter Patterson","T-4",U,"The exact Army comparison is empty. The uninitialed name and T-4 grade do not identify a candidate's earlier employer or assignment.",
           "Find the signed full name, original appointment and prior employment.",()),
    36005:("Robert M Patterson","Capt",U,"The padded comparison is empty. The common name and captain's grade do not establish which namesake's service or employer history applies.",
           "Get signed officer orders and dated earlier appointment.",()),
    36006:("Troy Patterson","Pfc",U,"The print says Danish c, with no completion. The exact Army comparison is empty; the notation does not establish citizenship, branch, or a previous organization.",
           "Find the complete note and signed wartime personnel documents before assigning a predecessor.",()),
    36007:("William N Patterson","1st Lt",U,"Earlier individual research attempts did not find independent corroboration linking this first lieutenant to a specific same-name candidate. There is no eligible digit-only Army check.",
           "Retain the original grade and name; seek the signed commission and first dated assignment.",()),
    36008:("William W Patterson","T-5",H,"The exact nonshared Army card records a December 1942 reserve entry and a machining group. Reserve entry does not establish active duty, a named factory or precise duties.",
           "Verify first activation and civilian workplace and identify the OSS transfer.",()),
    ARCHIMEDES:("Archimedes L Patti","Capt",H,"NARA's 1945 record and the university's Patti papers confirm the identity of the wartime OSS officer. The CIA history dates a Washington OSS role from mid-1944. The alleged 1940 War Department job remains unverified against a primary record.",
                "Start with the earlier Washington desk appointment, the original personnel jacket and the archival Patti research papers. Do not assign a 1940 civilian employer without the original record.",("patti-nara","patti-ucf","patti-chronology")),
    JOSEPH:("Joseph D Patti","Sgt",H,"The exact nonshared Army card dates May 1942 and lists a combined chauffeur and driver category. The original note French remains separate; neither field identifies a civilian employer or first OSS transfer.",
            "Find the exact workplace, earlier posting and service sequence; preserve the source's French note.",()),
    36011:("Donald J Patton","P-3",U,"Other same-name publications and career records lack a bridge to this P-3 civilian filing or a dated predecessor.",
           "Verify the signed appointment, contemporary office and earlier work without assuming a later career.",()),
}
M="name_agrees"
MATCHES={
    35938:[(M,"200443","261","enlistment")],
    GARDNER:[(M,"170344","039","enlistment")],
    35943:[(M,"180144","992","enlistment")],
    35944:[(M,"260146","480","enlistment")],
    JERE:[(M,"281144","039","enlistment")]*2,
    36002:[(M,"250143","138","enlistment")],
    36008:[(M,"111242","678","enlisted_reserve_corps")],
    JOSEPH:[(M,"180542","736","enlistment")],
}
EMPTY={35942,36001,36004,36005,36006}
PADDED={36001,36005}
NOTES={36001:"also AS",36006:"Danish c",JOSEPH:"French"}
OCCUPATIONS={
    35938:("Guards and watchmen, except crossing watchmen",172,"unknown"),
    GARDNER:("Professional occupations not elsewhere classified",171,"unknown"),
    35943:("Student; institution not named",304,"student"),
    JERE:("Professional occupations not elsewhere classified",171,"unknown"),
    36002:("Stock clerks",171,"unknown"),
    36008:("Machine-shop and related occupations",174,"unknown"),
    JOSEPH:("Chauffeurs and other drivers",174,"unknown"),
}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_page*100+source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE box_number=?""",(BOX,)))
    if len(rows)!=20 or {r[0] for r in rows}!=CASES.keys() or any(
        r[1:]!=(CASES[r[0]][1],LOC,NOTES.get(r[0])) for r in rows
    ):
        raise ValueError("Recheck Box 589 coverage, printed grade, notes or routing.")
    items={r["page"]*100+r["row"]:r for r in compare(db,archive,359,360,True,True)["rows"]
           if r["page"]*100+r["row"] in CASES}
    if items.keys()!=MATCHES.keys()|EMPTY:
        raise ValueError("Recheck Box 589 comparison eligibility.")
    for k,r in items.items():
        cards=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
               for m in r["matches"]]
        if cards!=MATCHES.get(k,[]) or r["shared_identifier"] or (
            r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit")
        ):
            raise ValueError(f"Recheck Army comparison at {k}.")
    ctx=items[GARDNER]["matches"][0]["private_card_context"]
    if (ctx["birth_year_code"],ctx["nativity_code"])!=("16","72"):
        raise ValueError("Recheck the original Army card's biographical fields.")


def findings(k):
    if k not in OCCUPATIONS:
        return []
    _,raw,code,layout=MATCHES[k][0]
    day=historical_entry_date(raw)
    title="Army Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "U.S. Army enlistment"
    label,im,kind=OCCUPATIONS[k]
    basis="temporal_relation_uncertain"
    roles=[
        result("army","U.S. Army",title,"military_assignment","medium",A,
               f"Recorded {day}; first active-duty unit and OSS transition not established",basis,
               f"The matching Army card records {title.lower()} on {day}.",
               "The card does not establish when active duty began or the date and direction of any OSS transfer.",
               ("army-data","tech"),("timeline",),start=day),
        result(None,None,label+" (Army civilian category)",kind,"medium",A,
               f"Category recorded on {day}; actual civilian dates unknown",basis,
               f"The Army record gives civilian category {code}: {label.lower()}.",
               "The category does not identify a named institution, employer, exact duties or last civilian job.",
               ("army-data",f"code-{im}"),("tech",)),
    ]
    if k!=GARDNER:
        return roles
    return roles+[
        result("michigan","University of Michigan","Teaching appointment (possible identity match)","employment","medium",C,
               "Reported in June 1939; title and start/end dates not established","documented_prewar",
               "A 1939 Harvard Crimson notice reports that fellowship recipient Gardner Patterson was teaching at the University of Michigan.",
               "The indexed Army man's birth year and state agree with the economist's federal biography, but the cross-branch chronology is unresolved. Teaching is documented for the candidate, not yet verified for this filing.",
               ("crimson",),("nomination","army-data","birth-code"),location=(None,"Michigan","United States"),field="named"),
        result("harvard","Harvard University","Economics graduate student (possible identity match)","student","medium",A,
               "Fellowship awarded in 1939; doctorate reported in 1942","documented_prewar",
               "The 1939 notice records the Harvard fellowship and the federal biography reports his 1942 Harvard doctorate in economics.",
               "The record is education, not Harvard employment. The candidate link to the indexed private remains probable.",
               ("nomination","crimson"),("army-data","birth-code"),end="1942",location=("Cambridge","Massachusetts","United States")),
        result("london","Office of the United States Treasury Representative in London","Treasury office affiliation (possible identity match)",
               "government_assignment","medium",A,"Documented November 1944; appointment and OSS dates unverified","temporal_relation_uncertain",
               "A November 1944 Treasury letter identifies Gardner Patterson in the office of its representative in London. An official June 1945 dispatch places him in the Treasury role in Athens.",
               "The documents establish the economist's official affiliations, not his branch sequence or when the indexed private joined OSS. No immediate or last civilian employer is inferred.",
               ("treasury-letter","frus"),("nomination","army-data","birth-code"),location=("London","England","United Kingdom")),
    ]


def revise_gardner(part,p,prior):
    att=next(a for a in part["research_attempts"] if a["key"]==p+"attempt-41")
    for a in part["affiliations"]:
        if a["key"] in {p+"41-3",p+"41-4",p+"41-5"}:
            a["identity_confidence"]=PROB
    claim=next(c for c in prior["claims"] if c["key"]=="identity-gardner-patterson-b738")
    if claim["person_id"]!=att["person_id"]:
        raise ValueError("Recheck identity claim target.")
    part["claims"].append(dict(claim,
        claim_text="The indexed Gardner Patterson matches the nonshared Army card. The economist of the same name remains a plausible but unconfirmed match.",
        evidence_excerpt=None,
        evidence_paraphrase="The Army and federal biography agree on name, birth year and birth state; the military and government affiliations still need an individual service bridge.",
        identity_match_assessment=MATCH_GARDNER,match_notes=MATCH_GARDNER,
        temporal_assessment="The dated Army and Treasury records do not establish the date of entry into OSS or the sequence between Army and Navy service.",
        sources=[dict(source_key=p+"index"),dict(source_key=p+"army-data"),
                 dict(source_key=p+"birth-code"),dict(source_key=p+"nomination",support_type="context_only"),
                 dict(source_key=p+"treasury-letter",support_type="context_only")]))


def existing_named(db,key,name):
    oid=db.execute("""SELECT o.organization_id FROM organizations o
                      LEFT JOIN affiliations a USING(organization_id)
                      WHERE o.canonical_name=? GROUP BY o.organization_id
                      ORDER BY count(a.affiliation_id) DESC,o.organization_id LIMIT 1""",(name,)).fetchone()
    if not oid:
        raise ValueError(f"Recheck organization: {name}.")
    return existing_org(db,key,oid[0])


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    prior=json.loads(PRIOR.read_text(encoding="utf-8"))
    idx,army,tech,codes=official()
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    bundle=dict(bundle_version="b1325-box589-closeout-v1",reviewer="Before OSS: Box 589 documentary closeout",
                **{k:[] for k in fields})
    for page in (359,360):
        p=f"b1325-p{page}-"
        docs=[
            dict(index_doc(idx,p,page,38 if page==359 else 1,BOX),
                 locator=f"Printed p. {page}; Box 589; protected fields withheld"),
            dict(army,key=p+"army-data",locator="Pinned Army file; exact and comparison-only padded fields"),
            dict(tech,key=p+"tech",locator="Army card layout, nativity, dates and occupation categories"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"Formal OSS dates",A),
            *[dict(codes,key=p+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
                   locator=f"Army occupation classification, PDF image {im}") for im in ((171,172,304) if page==359 else (171,174))],
        ]
        orgs=[existing_org(db,p+"army",ARMY_ID)]
        if page==359:
            treasury=existing_named(db,p+"department", "United States Department of the Treasury")
            orgs += [
                existing_named(db,p+"michigan","University of Michigan"),existing_named(db,p+"harvard","Harvard University"),
                dict(key=p+"london",canonical_name="Office of the U.S. Treasury Representative (London)",
                     historical_name="Office of the United States Treasury Representative in London",
                     organization_type="government office",sector="federal_government",city="London",
                     state_or_region="England",country="United Kingdom",parent_organization_id=treasury["organization_id"],
                     normalization_notes="The November 1944 Treasury letter names this London office; distinct from the Athens posting."),
            ]
            docs += [
                dict(codes,key=p+"birth-code",stable_url=codes["stable_url"]+"#page=20",
                     locator="State and County Code, Iowa (72), PDF image 20"),
                source(p+"nomination",PRESIDENCY,"United States International Trade Commission nomination of Gardner Patterson",
                       "Jimmy Carter","American Presidency Project, University of California Santa Barbara","1980-09-30",
                       "Biographical paragraphs: Iowa birth, university degrees and 1942–46 Treasury and Navy service",A),
                source(p+"crimson",HARVARD,"43 Men Awarded Fellowships For Graduate Study",None,"The Harvard Crimson",
                       "1939-06-02","Fellowship recipients; entry describing University of Michigan teaching",C),
                dict(source(p+"treasury-letter",TREASURY,"Diaries of Henry Morgenthau Jr., Volume 799",
                       "U.S. Department of the Treasury","Franklin D. Roosevelt Presidential Library, via FRASER","1944-11",
                       "Outgoing letter about establishing Treasury representation in Athens; dates a London office affiliation",A),
                     archival_identifier="Morgenthau Diaries, volume 799, November 26–28, 1944"),
                source(p+"frus",FRUS,"The Ambassador in Greece (MacVeagh) to the Secretary of State",
                       "Lincoln MacVeagh","U.S. Department of State, Office of the Historian","1945-06-18",
                       "FRUS 1945, volume VIII, document 194; Treasury representative attached to the Embassy",A),
                source(p+"trade","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1948/1948-03-01-BC.pdf#page=59",
                       "Broadcasting: advertiser and agency appointments",None,"Broadcasting Publications","1948-03-01",
                       "PDF image 59; Jere Patterson's postwar change of employers, start date at earlier employer unspecified",C),
            ]
        else:
            docs += [
                source(p+"patti-nara","https://docsteach.org/document/operational-priority-patti/",
                       "Operational Priority Communication from Archimedes Patti","Archimedes Patti","National Archives",
                       "1945","Wartime OSS communication; identity context only",A),
                source(p+"patti-ucf",UCF,"Archimedes L.A. Patti research papers archival notice",
                       None,"University of Central Florida Libraries","2017-09-22",
                       "Archimedes L. A. Patti Research Papers, 1922–1993; collection-level lead, not early service evidence",B),
                source(p+"patti-chronology","https://www.cia.gov/resources/csi/static/oss-ho-chi-minh.pdf#page=8",
                       "The OSS and Ho Chi Minh","Bob Bergin","Studies in Intelligence, Center for the Study of Intelligence",
                       "2018","PDF image 8; named Washington OSS desk from mid-1944",A),
            ]
        packed={}
        for k,(name,_,identity,match,follow,context) in CASES.items():
            if k//100!=page:
                continue
            status=IDENTITY if k==GARDNER else TEMPORAL if k in OCCUPATIONS else ARCHIVE
            packed[k%100]=(name,BOX,ARCHIVE,{35938:4,36007:19,ARCHIMEDES:3}.get(k,2),identity,status,None,match,
                           f"Box {BOX}, {LOC}: {follow}",
                           ("army-data",*context) if k in MATCHES or k in EMPTY else context,findings(k))
        part=assemble(db,started,completed,docs,orgs,packed,page=page,prefix=p,reviewer=bundle["reviewer"])
        for s in part["sources"]:
            s["access_date"]=DATE
        if page==359:
            revise_gardner(part,p,prior)
        for attempt in part["research_attempts"]:
            k=page*100+int(attempt["key"].rsplit("-",1)[-1])
            name,_,_,match,_,_=CASES[k]
            attempt.update(query_variant_type="box589_closeout",research_notes=match,rejection_reasons=match,
                           query_text=f"{name}: original grade and routing; eligible Army comparison; cited archival, contemporary and institutional sources as applicable.")
        for update in part["person_updates"]:
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(update["person_id"],)).fetchone()
            update["archival_review_priority"]=priority
        for k in fields:
            bundle[k].extend(part[k])
    return bundle


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        payload=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(payload)
    OUT.write_text(json.dumps(payload,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
