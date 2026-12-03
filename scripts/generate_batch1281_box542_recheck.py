"""Recheck Box 542, document four officers' backgrounds, and correct a chronology."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, _card_context, _tokens
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE = "2026-12-01"
BOX = 542
P = "b1281-box542-"
OUT = ROOT / f"research/evidence-box542-corsica_batch-1281_{DATE}.json"
OLD = "no_reliable_result_after_protocol"
EARLIER = "documented_prewar_employer_found"
VERIFIED = "verified_employer_found"
HOOVER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331570/full#page=4"
NY_GUARD = ("https://museum.dmna.ny.gov/unit-history/conflict/world-war-2-1939-1945/"
            "27th-infantry-division-world-war-two/27th-infantry-division-world-war-two-men-who-were-federalized-1940/"
            "27th-infantry-division-world-war-two-men-who-were-federalized-1940-last-names-beginning-m")
LOC = "https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/ms008041/ms008041.pdf#page=5"
LOC_EXHIBIT = "https://www.loc.gov/exhibits/mead/oneworld-learn.html"
AFI = "https://catalog.afi.com/Film/594-THE-NORTH-STAR"
PAFA = "https://pafaarchives.org/PAFA-DigitalArchives/RG020602_WCMini/RG020602_1916.pdf"
VASSAR = "7e20f55b-66aa-5e95-968d-39c338c86193"
NRC = "ed32f575-7ce2-5d31-9113-a0299f61cb6a"
HEARST = "90bde774-72dd-531c-ab8c-0251ee834578"
NRC_ROLE = "rhoda-metraux-national-research-council"
NRC_CLAIM = "employment-rhoda-metraux-national-research-council"

CASES = {
    5: Case("Helen B Moss",(0,0,2),"unresolved",ARCHIVE,
        "The original gives B and no grade. Both literal Army names have a different initial; public namesakes did not supply an OSS filing or dated pre-service link.",
        "Obtain signed full name, alternate filing name and first appointment; then look for dated earlier work."),
    6: Case("Robert F Moss",(3,9,112),"ambiguous",IDENTITY,
        "Three literal Army names agree on F and nine omit the middle initial. The printed P-D grade does not identify an Army candidate or prior workplace.",
        "Use signed full name and the employing office to test the candidate identities. Do not convert P-D to a military rank."),
    7: Case("Ellen P Mossberg",(0,0,0),"unresolved",ARCHIVE,
        "The rendered index gives Ellen P and Caf-7. No literal Army-name hit or independently matched civilian work record was located.",
        "Request signed name and federal personnel appointment, then compare earlier employer names or alternate surname."),
    8: Case("John Mossberg",(0,0,0),"unresolved",ARCHIVE,
        "The grade is Pvt with no middle initial. Later John Mossberg namesakes do not link this indexed filing to a wartime record.",
        "Obtain branch, full name and signed first assignment. If Army, compare the enlisted HQ roll 9 surname range.",("hq",)),
    9: Case("George N Mossholder",(0,0,0),"unresolved",ARCHIVE,
        "The literal name band and eligible numeric comparison are empty. Moss Holder and nearby Mossholder spellings remain search leads, not corrections.",
        "Request full name, signed reference and dated earlier unit or employment; compare HQ enlisted roll 9 only if Army.",("hq",)),
    12: Case("Robert S Moth",(0,0,1),"ambiguous",IDENTITY,
        "The exact private field has no match, and the sole literal Army given/surname entry gives L, not S. The printed Sgt does not resolve the mismatch.",
        "Pull at 230/86/37/02, not /03. Confirm middle name and branch before using any Army candidate.",("hq",)),
    16: Case("Rhoda Motraux",(0,0,0),"ambiguous",IDENTITY,
        "The rendered row unmistakably prints Motraux. The separate Rhoda Metraux P-4 entry is independently confirmed by the Library of Congress, but neither source connects the two filings. This is a possible variant, not a demonstrated duplicate.",
        "Compare Box 542 at 230/86/37/03 with Box 520 at 230/86/36/07. Obtain a signed or administrative cross-reference before merging or copying career evidence.",("metraux-index","loc")),
    19: Case("Veral D Mott",(1,0,0),"ambiguous",IDENTITY,
        "A January 1941 Army entry agrees on the uncommon name and middle initial, but the eligible shortened field has no match under comparison-only padding; the index gives no grade.",
        "Check the original signed field and any first assignment or earlier employment. Do not publish the Army occupation from the candidate yet.",("hq",)),
    21: Case("May Mott-Smith",(0,0,0),"ambiguous",IDENTITY,
        "The original P-2 row is distinct from Geoffrey A. Mott-Smith. The art exhibition catalog documents an exact-name artist, but it does not connect that artist or her work to OSS.",
        "Check signed wartime application, full name and earlier employer. Do not borrow Geoffrey's life or equate artistic exhibition with employment.",("pafa",)),
    22: Case("Dorothy M Mouinhan",(0,0,0),"unresolved",ARCHIVE,
        "The original spells Mouinhan. Moynihan and similar spellings are only discovery queries; no wartime filing or earlier employer ties a namesake to this Caf-5 row.",
        "Request signed surname and full middle name, and inspect documented predecessor organizations."),
    23: Case("Helen L Moulder",(0,0,0),"unresolved",ARCHIVE,
        "The index gives Caf-4 and L. Exact- and variant-name checks did not identify a documented wartime identity and earlier employer for this row.",
        "Request signed name and employing office, then check any earlier dated civilian appointment."),
    24: Case("Albert Moulton",(7,0,0),"ambiguous",IDENTITY,
        "The index gives no middle initial or grade; seven literal Army records contain this first and last name. No defensible wartime identifier selects one.",
        "Request full signed name, wartime branch or grade and previous employer; compare identities only after a second identifier is available."),
    25: Case("Ruth N Moulton",(0,0,0),"unresolved",ARCHIVE,
        "The original has middle initial N and grade Caf-5. Exact-name and directory or institutional leads lack a wartime identity and job bridge.",
        "Obtain the signed full name and appointment. Do not infer wartime work from a later reused or related name."),
    26: Case("Thomas T Moulton",(0,0,3),"ambiguous",IDENTITY,
        "The rendered row gives T and NO CO as printed. The three literal Army records have other initials. The exact-name film technician in a 1943 credit still has no OSS identity bridge.",
        "Request the original status notation and work history. Do not attach Hollywood film employment from the credit alone.",("afi",)),
}
EXACT = {
    13: ("Frank P Motisi",(1,1,0),"011242","649",173,"1942-12-01","Printing or publishing work, not elsewhere classified"),
    18: ("George L Mott",(2,3,16),"220143","133",171,"1943-01-22","Secretary"),
}
MOTOLA = 15
PLANNED_SLOTS = {24,25,26}


def validate_baseline(db, archive):
    flagged={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
             if r["source_page"]==332 and r["box_number"]==BOX}
    if flagged!=CASES.keys()|EXACT.keys()|{MOTOLA}:
        raise ValueError("Recheck Box 542 selection.")
    fields={r["row"]:r for r in compare(db,archive,332,332,True,True)["rows"] if r["row"] in flagged}
    if fields.keys()!=EXACT.keys()|{9,12,15,19}:
        raise ValueError("Recheck the eligible fields.")
    for r,x in fields.items():
        basis="seven_digit_zero_padded_lead" if r in (15,19) else "exact_eight_digit"
        eligible=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"],h["private_card_context"]["layout"])
                  for h in x["matches"]]
        expected=[("name_agrees",*EXACT[r][2:4],"enlistment")] if r in EXACT else []
        if x["comparison_basis"]!=basis or x["shared_identifier"] or eligible!=expected:
            raise ValueError(f"Recheck original match {r}.")
    names=[r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
               FROM source_records WHERE source_page=332 AND box_number=?""",(BOX,)) if r[0] in flagged]
    motola_entries=[]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        def payload():
            for line in f:
                if line[8:14]==b"MOTOLA" and _tokens(line[8:32].decode("ascii", "replace"))==["MOTOLA","MARIO","V"]:
                    motola_entries.append((line[41:47].decode("ascii"),_card_context(line)[-1]))
                yield line
        counts,n,sha=count_candidate_prefixes(names,payload())
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army name-band input.")
    for r in flagged:
        c=counts[r]
        got=(c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])
        if got!=(CASES[r].counts if r in CASES else EXACT[r][1] if r in EXACT else (1,0,0)):
            raise ValueError(f"Recheck Box 542 name band at {r}.")
    if motola_entries!=[("270141","125")]:
        raise ValueError("Recheck the Motola enlisted card linked by the state roster.")


def minutes(prefix, section):
    return dict(source(prefix+"minutes",HOOVER,"OSS personnel board minutes: Île Rousse, Corsica",
                       "Office of Strategic Services personnel board","Hoover Institution Library & Archives",
                       "1944-05-01",f"Morning session, item {section}, commissioned personnel interviews; protected field withheld",A),
                archival_identifier="HIA-GOODFELLOW-4-A-9-6-2")


def caps(prefix, key, name, org_type, sector, city=None, region=None, note=None):
    return dict(key=prefix+key,canonical_name=name,historical_name=name,organization_type=org_type,
                sector=sector,city=city,state_or_region=region,country="United States",normalization_notes=note)


def box542(db,started,completed):
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,332,5,BOX),locator="Printed p. 332, Box 542 rows 5–26; names and rank cells checked"),
        dict(idx,key=P+"metraux-index",stable_url=idx["stable_url"]+"#page=318",
             archival_identifier="RG 226, Entry A1-224, Box 520",locator="Printed p. 318 row 14; Rhoda Metraux, P-4; separate source record"),
        dict(army,key=P+"army",locator="Pinned extract for private-field and literal-name comparisons"),
        dict(tech,key=P+"tech",locator="Images 44–46; date and civilian occupation fields"),
        dict(source(P+"loc",LOC,"Rhoda Métraux Papers: a finding aid to the collection", "Manuscript Division staff",
                    "Library of Congress",None,"PDF p. 5, Biographical Note; OSS planning staff context only for the Box 542 filing",A),
             archival_identifier="MSS83228"),
        minutes(P,"VIII"),
        source(P+"guard",NY_GUARD,"27th Infantry Division WWII: men who were federalized in 1940, names M",
               None,"New York State Military Museum and Veterans Research Center",None,
               "Motola line: Headquarters Troop, 51st Cavalry Brigade; December 1939 entry; protected fields withheld",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100, Army enlisted roll 9 and officer roll 19; range pointers only",A),
        source(P+"pafa",PAFA,"Pennsylvania Academy of the Fine Arts: 1916 exhibitions catalogue",
               "Pennsylvania Academy of the Fine Arts","Pennsylvania Academy of the Fine Arts Archives","1916",
               "Artist index, May Mott-Smith: historical name lead only",A),
        source(P+"afi",AFI,"The North Star","AFI Catalog editors","American Film Institute",None,
               "1943 film credits, same-name film technician; no OSS linkage",B),
    ]
    for img in (171,173):
        docs.append(dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"Physical image {img}, checked civilian Army occupational group"))
    orgs=[existing_org(db,P+"army-org",ARMY_ID),
          caps(P,"guard-org","Headquarters Troop, 51st Cavalry Brigade (New York National Guard)",
               "National Guard headquarters troop","military",region="New York",
               note="The museum roster gives Headquarters Troop, 51st Cavalry Brigade; do not conflate this earlier unit with the infantry posting or assume continuous service through the roster's administrative end date.")]
    cases={r:(c.name,BOX,OLD,5 if r in PLANNED_SLOTS else 1,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for r,c in CASES.items()}
    for r,(name,_,_,_,img,day,label) in EXACT.items():
        extra=" The index's abbreviated note 'docume' is retained, not expanded." if r==18 else ""
        text=f"The name and exact nonshared field match the Army entry dated {day}.{extra} The civilian field names no employer."
        cases[r]=(name,BOX,OLD,1,"high_confidence",OCCUPATION,None,text,
                  f"Box {BOX}: verify exact duties, named employer, dates and first OSS posting.",
                  ("army","tech",f"code-{img}"),[
            result(None,None,f"{label} (Army civilian category)","unknown","medium",A,f"Recorded on {day}",
                   "temporal_relation_uncertain",f"{name}'s matched Army record gives the civilian category {label.lower()} on {day}.",
                   "The date is when the occupation was recorded, not proof of the job's duration or position before first OSS service.",
                   ("army",f"code-{img}"),("tech",))
        ])
    cases[MOTOLA]=("Mario V Motola",BOX,OLD,1,"confirmed",ARCHIVE,None,
        "The May 1944 OSS board interviewed the exact initialized name as an Infantry first lieutenant; the protected officer reference agrees with the indexed Lt. The state roster's separate enlisted reference and exact name agree with the federal Army entry.",
        "Box 542: request signed civilian history, OCS school and immediate infantry unit orders; the minutes identify Army service but not a pre-OSS civilian employer.",
        ("minutes","guard","army","hq"),[
        result("army-org","Army","Army service; later infantry officer","military_assignment","confirmed",A,
               "Army entry January 1941; OCS graduation August 1942; assigned to OSS August 1943","strongly_date_bounded",
               "The May 1944 OSS board records Motola's Army entry in January 1941, OCS graduation in August 1942 and assignment to OSS in August 1943 as an infantry officer.",
               "The minutes establish the Army pathway and dates but do not identify his last parent unit or exact release date.",
               ("minutes",),("guard",),start="1941-01",end="1943-08",immediate=True),
        result("guard-org","Headquarters Troop, 51st Cavalry Brigade","National Guard member","military_assignment","high",A,
               "Museum roster records December 5, 1939 entry","documented_prewar",
               "The New York State Military Museum roster places Motola in Headquarters Troop, 51st Cavalry Brigade, with a December 1939 entry date.",
               "This is an earlier institutional record, not proof he entered OSS from this troop. The roster's later end field is not used to date an active posting.",
               ("guard",),("minutes",),start="1939-12-05",location=(None,"New York","United States")),
        result(None,None,"Office machine operator (Army civilian category)","unknown","medium",A,
               "Recorded at January 27, 1941 Army entry","documented_prewar",
               "The Army record matched through the state roster classifies Motola in office machine operation.",
               "The date is the Army recording date; the record names no company or office and does not date his tenure.",
               ("army","guard","code-171"),("tech","minutes")),
    ])
    out=assemble(db,started,completed,docs,orgs,cases,page=332,prefix=P,reviewer="Before OSS: Box 542 and 1944 OSS minutes")
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r==MOTOLA:
            a["query_variant_type"]="signed_officer_reference_minuted_chronology"
            continue
        c=CASES[r].counts if r in CASES else EXACT[r][1]
        a.update(query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {sum(c)} records, not identified people.",
                 rejection_reasons=cases[r][7])
    return out


def minutes_cases(db,started,completed,page):
    idx,*_=official()
    p=f"b1281-p{page}-"
    box,row,name,old,section,identity={
        197:(318,23,"Kermit N Haseley",IDENTITY,"II","high_confidence"),
        337:(551,31,"Gerard S Napoletano",OLD,"XI","confirmed"),
        444:(738,23,"George A Stapleton",ARCHIVE,"I","confirmed"),
    }[page]
    docs=[index_doc(idx,p,page,row,box),minutes(p,section)]
    if page==197:
        orgs=[existing_org(db,p+"hearst",HEARST)]
        roles=[result("hearst","Hearst newspapers","Promotion staff member","employment","high",A,
                      "Civilian work before Army service; exact dates not recorded","documented_prewar",
                      "The 1944 board describes the officer's earlier civilian work promoting Hearst newspapers.",
                      "His Army entry is recorded in October 1942; the document does not date the end of Hearst work or identify an intervening civilian job or particular paper.",
                      ("minutes",),field="named")]
        match=("The minutes print Kermit H. Hasley, while the index prints Kermit N Haseley. The surname differs by one letter and the middle initial differs, "
               "but the given name and protected officer reference agree. The meeting identifies a Signal Corps second lieutenant; "
               "preserve both spellings and initials, and retain the original's blank rank.")
        follow="verify the signed spelling and the specific Hearst title, publication and dates, and recover the posting immediately before OSS."
    elif page==337:
        orgs=[caps(p,"uses","United States Employment Service","federal employment service","federal_government",
                   note="Do not infer the specific local office or its administrative department from this interview.")]
        roles=[result("uses","U. S. Employment Service","Occupational analyst","employment","confirmed",A,
                      "Civilian experience before Army/OSS; employer dates not stated","documented_prewar",
                      "The 1944 OSS board identifies Gerard S. Napoletano's civilian work as an occupational analyst for the U.S. Employment Service.",
                      "The minutes record Army entry in April 1942 and an OSS assignment in April 1943; they do not give the tenure or an exact civilian handoff.",
                      ("minutes",),field="named")]
        match=("The full initialized name and protected officer reference agree. The board records a first lieutenant, "
               "where the index prints Capt; the two observations do not date the grade change.")
        follow="identify the Employment Service office, dates of employment, and whether another job intervened before Army entry."
    else:
        orgs=[caps(p,"clerk","Clerk of the Courts of Detroit","court clerk's office","state_or_local_government",
                   "Detroit","Michigan","Descriptive as found, without assigning a specific court jurisdiction.")]
        roles=[
            result("clerk","Clerk of the Courts of Detroit","Recorder","employment","confirmed",A,
                   "Five years in civilian life; calendar dates unknown","documented_prewar",
                   "Stapleton told the 1944 board he had worked for five years as recorder for the Clerk of the Courts of Detroit.",
                   "The account sequences this work after his own business and before Army service. It does not provide calendar dates or state an exact civilian-to-military handoff.",
                   ("minutes",),field="named",location=("Detroit","Michigan","United States")),
            result(None,None,"Owner of advertising and promotion business","self_employment","high",A,
                   "Before the Detroit court job; exact dates unknown","documented_prewar",
                   "The 1944 board places Stapleton's management of his own advertising and promotion business before the court job.",
                   "Business name, legal form, location and dates are not supplied.",("minutes",)),
        ]
        match=("The indexed full initialized name and protected officer reference match the May 1944 board record; "
               "the minutes give Major and the index Lt Col. Neither proves when the grade changed.")
        follow="verify the court jurisdiction and service dates, the advertising firm's historical name, and the final unit orders."
    out=assemble(db,started,completed,docs,orgs,{row:(name,box,old,1,identity,EARLIER,
                 ["Kermit H. Hasley","Kermit Hasley"] if page==197 else None,match,
                 f"Box {box}: {follow}",("minutes",),roles)},page=page,prefix=p,
                 reviewer="Before OSS: 1944 board interviews")
    if page==197:
        out["person_updates"][0].update(commissioned_officer=True,personnel_category="commissioned_army_officer")
    out["research_attempts"][0]["query_variant_type"]="signed_officer_reference_and_contemporary_civilian_statement"
    return out


def correct_metraux(db,started,completed):
    p="b1281-p318-"
    row=14
    pid,old_basis,immediate,last=db.execute("""
        SELECT p.person_id,a.pre_oss_temporal_basis,a.immediate_pre_oss,a.last_civilian_pre_service
        FROM source_records s JOIN person_source_links USING(source_record_id) JOIN person_entities p USING(person_id)
        JOIN affiliations a USING(person_id) WHERE s.source_page=318 AND s.source_row_number=? AND a.affiliation_id=?
        """,(row,_stable_id("affiliation",NRC_ROLE))).fetchone()
    if (old_basis,immediate,last)!=("explicit_immediate",1,1):
        raise ValueError("Review prior Métraux handoff notation.")
    idx,*_=official()
    docs=[
        index_doc(idx,p,318,row,520),
        dict(source(p+"loc",LOC,"Rhoda Métraux Papers: a finding aid to the collection","Manuscript Division staff",
                    "Library of Congress",None,"PDF p. 5 Biographical Note; 1934 degree, 1942–1943 research post, 1943 fieldwork and OSS",A),
             archival_identifier="MSS83228"),
        source(p+"exhibit",LOC_EXHIBIT,"Technology and Social Change: Margaret Mead","Manuscript Division",
               "Library of Congress",None,"Wartime food-habits collaboration named; contextual only for sequencing",A),
    ]
    orgs=[existing_org(db,p+"vassar",VASSAR),existing_org(db,p+"nrc",NRC)]
    roles=[
        result("nrc","Committee on Food Habits, National Research Council","Research assistant","employment","confirmed",A,
               "1942–1943; unknown exact end or transfer date","probable_immediate",
               "The Library of Congress chronology documents Métraux's work as a research assistant for the Committee on Food Habits in 1942–1943.",
               "The same chronology gives a 1943 Mexico fieldwork entry and OSS planning staff in 1943–1945. The source confirms the employer, not an explicit direct transfer or the final civilian position.",
               ("loc",),("exhibit",),field="named",start="1942",end="1943"),
        result("vassar","Vassar College","Undergraduate student","student","confirmed",A,
               "B.A. awarded in 1934; enrollment start date not supplied","documented_prewar",
               "The Library of Congress chronology records Métraux's 1934 B.A. at Vassar College.",
               "Education only; there is no evidence of employment by the college.",("loc",),end="1934",
               location=("Poughkeepsie","New York","United States")),
    ]
    note=("The confirmed Box 520 entry is Rhoda Metraux, P-4. The manuscript collection dates her OSS planning-staff service. "
          "The Motraux row in Box 542 has no record-level cross-reference and remains separate.")
    out=assemble(db,started,completed,docs,orgs,{row:("Rhoda Metraux",520,VERIFIED,5,"confirmed",VERIFIED,None,note,
                 "Box 520: verify exact departure from the committee, the 1943 fieldwork's sponsorship, and first OSS appointment; compare Box 542 only for a signed filing link.",
                 ("loc","exhibit"),roles)},page=318,prefix=p,reviewer="Before OSS: Métraux temporal correction")
    a,c=out["affiliations"][0],out["claims"][0]
    if a["person_id"]!=pid:
        raise ValueError("The Métraux person ID changed.")
    a["key"]=NRC_ROLE
    c.update(key=NRC_CLAIM,affiliation_key=NRC_ROLE)
    out["research_attempts"][0].update(query_variant_type="correct_employer_handoff_and_record_education",
        rejection_reasons="The year-level chronology does not explicitly say she transferred directly from the Committee to OSS; 1943 fieldwork may matter.")
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End of review precedes start.")
    validate_baseline(db,archive)
    out=box542(db,started,completed)
    out["bundle_version"]="b1281-box542-corsica-v1"
    for part in (correct_metraux(db,started,completed),*(minutes_cases(db,started,completed,n) for n in (197,337,444))):
        for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[k].extend(part[k])
    for d in out["sources"]:
        d["access_date"]=DATE
    return out


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--database",type=Path,required=True)
    ap.add_argument("--army-zip",type=Path,required=True)
    ap.add_argument("--started",required=True)
    ap.add_argument("--completed",required=True)
    a=ap.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as d:
        bundle=build(d,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
