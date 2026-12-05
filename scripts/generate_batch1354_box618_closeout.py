"""Box 618: separate supported education, coded occupations, and a withheld CBS lead."""
from __future__ import annotations

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE,BOX,LOCATION = "2026-12-05",618,"230/86/38/07"
PREFIX = "b1354-box618-"
OUT = ROOT / f"research/evidence-box618-closeout_batch-1354_{DATE}.json"
U,H,X = "unresolved","high_confidence","conflicting"
EARLY,UNCERTAIN = "documented_prewar","temporal_relation_uncertain"
PRENZEL,PRESNELL,PRESTER,PRESTON,PRETE,PRETZAT = 37632,37635,37641,37645,37702,37703
ARMY = {
    PRESTON: ("040343","1943-03-04","992","Students",304),
    PRETE: ("050743","1943-07-05","022","Lawyers and judges",171),
    PRETZAT: ("150243","1943-02-15","097","Managers and officials, not elsewhere classified",171),
}
PADDED = {37638,37643,37701}
NO_HIT = PADDED | {37637}
NOTES = {37634:"Extract fr",37637:"Refer to",37646:"Also 016"}
CBS_REVIEW = (
    "Trade notices describe an Oscar Presnell employed by CBS before joining the Signal Corps in 1943 and "
    "returning to CBS in 1945. Neither gives the initial or a military identifier. The radio directory supplies "
    "Oscar L. Presnell Jr., not a bridge to the CBS employee or the indexed file. A private Army name scan "
    "finds a different middle initial, not an accepted exact match."
)

CASES = {
    PRENZEL:("Howard V Prenzel",X,"conflicting_sources","conflicting_sources",4,[],
        "The exact protected field corresponds to a different Army name in the reserve file. This does not identify the printed person, and the postwar exact-name reference does not resolve the wartime name conflict.",
        "Request the original indexed file and signed Army identifier; do not transfer the conflicting card's reserve date or occupation.",
        ("army-data",),'"Howard V Prenzel" OR "Howard Prenzel" Army WWII OSS'),
    37633:("Ethel M Prescott",U,ARCHIVE,ARCHIVE,3,[],
        "The indexed CAF-4 grade gives no reliable employer or expanded middle name. Wartime sources searched do not identify a matching appointment.",
        "Verify the signed civilian appointment and work history before adopting a namesake.",(),
        '"Ethel M Prescott" "Office of Strategic Services" civilian 1940; "Ethel M. Prescott" wartime employment'),
    37634:("Henry S Prescott",U,ARCHIVE,ARCHIVE,3,[],
        "The printed Extract fr note does not identify the original document. No corroborated pre-OSS position could be attached to this name.",
        "Find the parent extract and a corroborating personal identifier.",(),
        '"Henry S Prescott" "Office of Strategic Services" wartime; "Henry S. Prescott" WWII assignment'),
    PRESNELL:("Oscar L Presnell",U,ARCHIVE,"needs_identity_review",3,[],
        "Contemporary sources suggest a lead, but none provides enough corroborating evidence to identify the person in the indexed filing.",
        "Seek a personal service record or original appointment with a corroborating identifier before naming an employer.",
        ("radio-cbs","broadcasting","callbook","army-data"),'"Oscar L Presnell" OSS "Oscar Presnell" CBS Signal Corps 1943; "Oscar L. Presnell Jr." radio 1940 1945'),
    37636:("Sylvia Press",U,ARCHIVE,ARCHIVE,3,[],
        "No inspected source connects an earlier appointment to the unnumbered Sylvia Press filing. Treat hits on the word press as text, not name evidence.",
        "Recover full signed name and dates from the application or first appointment.",(),
        '"Sylvia Press" "Office of Strategic Services" WWII; "Sylvia Press" 1940 1941 wartime work'),
    37637:("Theodore R Press",U,ARCHIVE,ARCHIVE,3,[],
        "The printed Refer to note is incomplete and the exact protected Army comparison finds no result. This is not a link to Sylvia Press or another name.",
        "Read the referenced file and confirm the original identifier before matching any biography.",("army-data",),
        '"Theodore R Press" "Office of Strategic Services" WWII; "Theodore R. Press" WWII army'),
    37638:("Van W Pressley",U,ARCHIVE,ARCHIVE,3,[],
        "The padded comparison finds no Army match. Later genealogy references provide no direct wartime bridge or prior employment.",
        "Confirm the signed name, protected number and first dated assignment before adopting a namesake.",("army-data",),
        '"Van W Pressley" WWII OSS; "Van W. Pressley" WWII employment military'),
    37639:("Margaret W Pressly",U,ARCHIVE,ARCHIVE,3,[],
        "No exact dated appointment has been matched to the CAF-5 grade. Pressley references are not variant evidence for this filing.",
        "Find signed spelling and prior work through the civilian application.",(),
        '"Margaret W Pressly" "Office of Strategic Services" wartime; "Margaret W Pressly" 1940 OR 1941 OR 1942'),
    37640:("Corinne Pressman",U,ARCHIVE,ARCHIVE,3,[],
        "Same and partial-name hits do not name a wartime job tied to this civilian CAF-4 filing.",
        "Obtain a dated appointment and original name before attributing another source's employment.",(),
        '"Corinne Pressman" "Office of Strategic Services" WWII; "Corinne Pressman" 1940 OR 1941 OR 1942 OR 1943'),
    PRESTER:("Julio Prester",H,ARCHIVE,"occupation_only_found",3,["Julije Prester"],
        "Torkar cites a June 1944 OSS record that names Julio Prester, the spelling used by the printed index and the Persico Papers inventory. Maštruko names Julije Prester as a radiotelegraphist in the related 1943 group recruited through the Yugoslav seafarers' club. The unusual corresponding name, wartime group, and OSS connection support the variant. No earlier ship, employer, club membership or personal recruitment order is established.",
        "Review the Persico folder and the cited RG 226 report for original identity and recruitment evidence; seek a pre-service radio or merchant crew record.",
        ("persico",),'"Julio Prester" OR "Julije Prester" OSS radio 1943; "Julio Prester" Yugoslav Persico; "Julije Prester" radio 1940 1942 ship'),
    37642:("Doris W Preston",U,ARCHIVE,ARCHIVE,3,[],
        "The source row lacks a separately corroborating first appointment; same-name search results do not identify a civilian employer.",
        "Look for expanded middle name and dated hiring or transfer in the original record.",(),
        '"Doris W Preston" "Office of Strategic Services" WWII; "Doris W. Preston" wartime occupation'),
    37643:("Howard J Preston",U,ARCHIVE,ARCHIVE,4,[],
        "The padded Army field has no match, and postwar military namesakes do not resolve the ungraded filing.",
        "Read the original protected identifier and verify branch or civilian appointment before accepting a candidate.",("army-data",),
        '"Howard J Preston" "Office of Strategic Services" officer WWII; "Howard J. Preston" 1942 Army OSS'),
    37644:("James R Preston",U,ARCHIVE,ARCHIVE,4,[],
        "Name and first lieutenant grade alone do not distinguish the multiple military leads. No dated assignment is attributed.",
        "Confirm the commission, full name and early unit from the original.",(),
        '"James R Preston" "Office of Strategic Services" first lieutenant OSS; "James R. Preston" WWII 1st Lt occupation'),
    PRESTON:("John E Preston",H,ARCHIVE,TEMPORAL,3,[],
        "The exact protected field and name agree on the March 1943 Army entry. The student category does not identify any particular school, and dated postwar professional references are not a bridge to one.",
        "Look for a named school, first OSS orders and earlier civilian work where applicable.",(),
        '"John E Preston" "Office of Strategic Services" WWII student Army; "John E. Preston" WWII 1943 school'),
    37646:("Julia J Preston",U,ARCHIVE,ARCHIVE,3,[],
        "The printed Also 016 cross-reference is literal; it does not supply a prior workplace or enough information to merge another entry.",
        "Compare the cited filing and original civilian appointment before changing identity or attributing an employer.",(),
        '"Julia J Preston" "Office of Strategic Services" wartime; "Julia J. Preston" WWII CAF'),
    37701:("Thomas G Presutti",U,ARCHIVE,ARCHIVE,3,[],
        "The padded Army search has no match and wartime name variants lack independent corroborating identifiers.",
        "Check the protected field and signed spelling of the name before using civilian or Army leads.",("army-data",),
        '"Thomas G Presutti" "Office of Strategic Services" WWII; "Thomas G. Presutti" Army occupation'),
    PRETE:("Samuel J Prete",H,ARCHIVE,TEMPORAL,3,[],
        "The exact protected match records July 1943 Army entry and the combined lawyers and judges category. It supplies neither an exact civilian title nor a firm, court or graduation date.",
        "Find a dated bar listing or practice record with another identifier and establish the first personal OSS assignment.",(),
        '"Samuel J Prete" lawyer "Office of Strategic Services" 1943; "Samuel J. Prete" lawyer obituary Army WWII'),
    PRETZAT:("Walter Pretzat",H,ARCHIVE,TEMPORAL,3,[],
        "The rare full name and exact Army field agree. Carnegie's prewar alumni magazine credits him on a Department of Printing student project. Yale's Army Specialized Training Division lists his individual transcript. Neither credits institutional employment, and the Yale catalog does not date his personal course relative to OSS.",
        "Request the Yale course and dates as access permits, early employment records, and the first individual OSS transfer order.",(),
        '"Walter Pretzat" Carnegie student printing 1941 Behind the Type; "Walter Pretzat" Army Yale specialized training wartime'),
}


def check_scope(db,archive):
    rows=db.execute("""select source_page*100+source_row_number,archive_location,notes_raw
        from source_records where box_number=? order by 1""",(BOX,)).fetchall()
    if rows!=[(r,LOCATION,NOTES.get(r)) for r in CASES]:
        raise ValueError("Box 618 printed coordinates, location or notes changed.")
    hits={m["page"]*100+m["row"]:m for m in compare(db,archive,376,377,True,True)["rows"]
          if m["page"]*100+m["row"] in CASES}
    if set(hits)!=set(ARMY)|NO_HIT|{PRENZEL}:
        raise ValueError("Box 618 comparison coverage changed.")
    for r,m in hits.items():
        basis="seven_digit_zero_padded_lead" if r in PADDED else "exact_eight_digit"
        values=[(v["name_alignment"],v["army_entry_date_code"],v["civilian_occupation_code"],v["private_card_context"]["layout"])
                for v in m["matches"]]
        if r==PRENZEL:
            if (m["comparison_basis"],m["shared_identifier"],[v[0] for v in values])!=(basis,False,["name_conflict"]):
                raise ValueError("Recheck the Prenzel name conflict.")
            continue
        expected=[("name_agrees",ARMY[r][0],ARMY[r][2],"enlistment")] if r in ARMY else []
        if (m["comparison_basis"],m["shared_identifier"],values)!=(basis,False,expected):
            raise ValueError(f"Army comparison changed at {r}.")


def roles(r):
    records=[]
    if r in ARMY:
        _,day,code,label,image=ARMY[r]
        records.extend([
            result("army","U.S. Army","U.S. Army enlistment","military_assignment","medium",A,"day",UNCERTAIN,
                   f"The linked Army card dates enlistment to {day}.",
                   "Enlistment after OSS was formed does not date this person's first OSS assignment or establish sequence.",
                   ("army-data","tech"),start=day),
            result(None,None,label+" (Army civilian category)","student" if r==PRESTON else "unknown","medium",A,
                   "Category recorded at enlistment; dates of civilian activity unknown",UNCERTAIN,
                   f"The linked Army card lists civilian category {code}: {label}.",
                   "The code does not name a school, firm, court, paid position or employer.",
                   ("army-data",f"code-{image}"),("tech",)),
        ])
    if r==PRESTER:
        records.append(result(None,None,"Radiotelegraphist","unknown","medium",C,
            "Described at recruitment in 1943; earlier employment dates uncertain",UNCERTAIN,
            "Maštruko describes Julije Prester as a radiotelegraphist in the group recruited in 1943.",
            "Torkar identifies the indexed Julio Prester in a June 1944 OSS source. The accounts do not name a radio employer, prove merchant service on a specific ship, or date his earlier work.",
            ("seafarers",),("torkar","persico")))
    if r==PRETZAT:
        records.extend([
            result("carnegie","Carnegie Institute of Technology","Department of Printing student project contributor","student","high",B,
                "Student project began in fall 1939 and was published by spring 1941; personal enrollment dates unknown",EARLY,
                "Carnegie’s alumni magazine credits Walter Pretzat with design and composition on the Department of Printing student production of Behind the Type.",
                "This is a documented prewar student affiliation, not a degree, exact enrollment period or paid institutional work.",
                ("carnegie-article",),("army-data","yale-finding"),location=("Pittsburgh","Pennsylvania","United States")),
            result("yale","Yale University","Army Specialized Training Program student","student","medium",B,
                "Wartime transcript indexed; exact dates and course not established",UNCERTAIN,
                "Yale’s archival inventory lists an Army Specialized Training Program student transcript in Walter Pretzat’s name.",
                "The finding aid verifies the student record, not a civilian job, course, graduation, or sequence relative to the first OSS assignment.",
                ("yale-finding",),("army-data","carnegie-article"),location=("New Haven","Connecticut","United States")),
        ])
    return records


def documents(db,page):
    p=f"{PREFIX}{page}-"
    idx,army,tech,codes=official()
    low,high = (32,46) if page==376 else (1,3)
    docs=[
        dict(index_doc(idx,p,page,low,BOX),locator=f"Printed p. {page}, rows {low}–{high}; protected fields withheld"),
        dict(army,key=p+"army-data",locator="Box 618 protected-field comparisons; protected identifiers withheld"),
        dict(tech,key=p+"tech",locator="Army-entry date and civilian-occupation fields"),
    ]
    img=304 if page==376 else 171
    docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",locator=f"Physical codebook image {img}"))
    orgs=[existing_org(db,p+"army",ARMY_ID)]
    def doc(k,url,title,author,repository,date,locator,grade,identifier=None):
        d=source(p+k,url,title,author,repository,date,locator,grade)
        if identifier:
            d["archival_identifier"]=identifier
        docs.append(d)
    if page==376:
        doc("seafarers","https://hrcak.srce.hr/file/308367#page=2",
            "Književnik Louis Adamič i jugoslavenski pomorci u SAD za vrijeme drugog svjetskog rata",
            "Toma Maštruko","Naše more / Hrčak","1982","Vol. 29, no. 3–4, pp. 107–108; pre-recruitment radiotelegraphist in second group",C)
        doc("torkar","https://www.rutars.net/sr_01_stefan_rutar/sr_2400_kultzadeve/sr_2425_andkbnabor/sr_242524_ozvavmvslo/Torkar-Blaz.pdf#page=126",
            "Ozadje delovanja misij ameriške obveščevalne službe OSS v Sloveniji (1943–1945)","Blaž Torkar",
            "University of Primorska, Faculty of Humanities Koper","2010","Physical image 126, printed p. 115 and note 205",C,
            "Cites Civilian Agents, June 26, 1944; NARA RG 226, E 165, box 9, folder 93")
        doc("persico","https://cdn.calisphere.org/data/13030/c1/tf0d5n97c1/files/tf0d5n97c1.pdf#page=5",
            "Preliminary Inventory to the Joseph E. Persico Papers, 1943–1980",None,"Hoover Institution Library & Archives",None,
            "Printed p. 4; Box 4, Julio Prester folder listing; contents not inspected",B,"81137, Box 4")
        doc("radio-cbs","https://www.worldradiohistory.com/Archive-Radio-Daily/RD-1943/RA-1943-06.pdf#page=136",
            "CBS Engineering Dept. in Personnel Changes",None,"Radio Daily / World Radio History","1943-06",
            "Printed p. 4, physical image 136; contemporaneous studio technician and Signal Corps departure notice; identity lead only",C)
        doc("broadcasting","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1945/1945-11-12-BC.pdf#page=96",
            "News: Oscar Presnell returns to CBS",None,"Broadcasting / World Radio History","1945-11-12",
            "Physical image 96; return to CBS after Army service; identity lead only",C)
        doc("callbook","https://leehite.org/callbooks/Spring_1940_Radio_Amateur_Callbook.pdf#page=136",
            "Radio Amateur Call Book Magazine, Spring 1940",None,"Radio Amateur Call Book Magazine","1940",
            "Physical image 136; Oscar L. Presnell Jr., Cincinnati; amateur license is not employment or proof of OSS identity",C)
    else:
        orgs.extend([
            existing_org(db,p+"carnegie","2e6df4f4-0b85-535e-8eca-6ec228be9e52"),
            existing_org(db,p+"yale","918dedde-f9d1-5db1-8304-5c218a06b9b5"),
        ])
        doc("carnegie-article","https://iiif.library.cmu.edu/file/ALU_1941_026_004_06001941/ALU_1941_026_004_06001941.pdf#page=12",
            "Behind the Type",None,"Carnegie Alumnus / Carnegie Mellon University Libraries","1941-06",
            "Vol. 26, no. 4, printed pp. 6 and 10; describes the student enterprise and names the contributors",B)
        doc("yale-finding","https://ead-pdfs.library.yale.edu/2768.pdf#page=64",
            "Guide to the Army Specialized Training Division, Yale University, Records",None,"Yale University Library",None,
            "Physical image 64; Army Specialized Training Program student transcripts: Pretzat, Walter",B,
            "RU 89; accession 2005-A-117, box 3, folder 1029")
    return docs,orgs


def withheld_cbs(person_id):
    """Store real candidate evidence without placing it on the public profile."""
    p=f"{PREFIX}376-"
    return dict(key=p+"presnell-cbs-lead",person_id=person_id,claim_type="last_civilian_pre_service",
        claim_text="Withheld lead: an Oscar Presnell was a CBS studio technician before Signal Corps service.",
        evidence_paraphrase="Radio Daily reports his departure in June 1943, and Broadcasting reports that an Oscar Presnell returned to the technical staff after Army discharge in 1945.",
        identity_match_assessment="No protected identifier or first OSS posting connects the engineer in the trade press to the indexed Oscar L. Presnell.",
        temporal_assessment="The trade sources date a civilian-to-Army transition, not a dated OSS transfer or an accepted identity match.",
        match_notes="Do not publish as the indexed person's job unless the military or employment record supplies another corroborating identifier.",
        source_quality=C,claim_confidence="low",publication_status="withheld_low_confidence",
        sources=[dict(source_key=p+"radio-cbs"),dict(source_key=p+"broadcasting"),
                 dict(source_key=p+"callbook",support_type="context_only")])


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes research.")
    db.execute("PRAGMA temp_store=MEMORY")
    check_scope(db,archive)
    out={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    reviewer="Before OSS: Box 618 documentary review"
    for page in (376,377):
        p=f"{PREFIX}{page}-"
        docs,orgs=documents(db,page)
        rows={r%100:(name,BOX,prior,attempt,identity,new,variants,assessment,f"Box 618: {follow}",context,roles(r))
              for r,(name,identity,prior,new,attempt,variants,assessment,follow,context,_) in CASES.items() if r//100==page}
        b=assemble(db,started,completed,docs,orgs,rows,page=page,prefix=p,reviewer=reviewer)
        for d in b["sources"]:
            d["access_date"]=DATE
        for a in b["research_attempts"]:
            r=page*100+int(a["key"].rsplit("-",1)[-1])
            a.update(query_text=CASES[r][-1],query_variant_type="box618_documentary_review",
                     research_notes=CASES[r][6],rejection_reasons=CASES[r][6])
            if r==PRESNELL:
                a.update(outcome="candidate_found",research_notes=CBS_REVIEW,rejection_reasons=CBS_REVIEW,
                         candidate_sources_rejected=1)
                b["claims"].append(withheld_cbs(a["person_id"]))
        for u in b["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for key in out:
            out[key].extend(b[key])
    return dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**out)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
