"""Review Box 718 with distinct World War I, school, civic and Army affiliations."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import re
import sqlite3
import subprocess

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old

BOX, DATE, PREFIX = 718, "2026-12-06", "b1454-box718-"
OUT = ROOT / f"research/evidence-box718-closeout_batch-1454_{DATE}.json"
SLAUTA, SLEPICKA, SLESICKI, SLETTA = (431,36),(431,41),(431,42),(431,43)
SLOANE, SLOCKBOWER, CAPT, SLOCUM, SLOTKIN, SLOVIC = ((432,r) for r in (4,5,6,7,10,12))
SLOCUM_ID = ("The distinctive full name and original World War I protected identifier agree across the OSS index "
             "and the North Dakota roster. Densho links the same veteran to later OSS work. The state roster "
             "and Densho report different birth years; no birth year is selected from that disagreement.")
SLOTTING = ("The nonshared protected field and surname agree. The exact original initials A N match the "
            "expansion Aaron N on the Army card, not a different person. The card gives a civilian secondary-school "
            "grouping, not the name of a school. Later education records are not backdated.")
SLEPICKA_ID = ("The rare given and family names and the exact nonshared protected field agree. "
              "The Army card omits the index's middle initial L; an omission does not establish a contradiction.")
SLOCKBOWER_ID = ("Two contemporary Drew notices support the same uncommon full name and the sequence of "
                 "campus work, 1940 class and later 1941 Army service. The OSS-index link remains probable. "
                 "Neither Drew notice identifies this student with the railroad roster's name entry.")
SLAUTA_ID = ("The Army's official Quartermaster history names Michael Slauta in wartime Quartermaster work. "
             "The comparison-only padded field did not yield a matching bulk Army card. "
             "The distinct name and compatible military context do not date an OSS transfer.")

ROWS = {
    (431,35):("Alden V Slattengren",U,ID,"A postwar University of Minnesota publication names an Alden Slattengren, but does not date a pre-OSS job or prove the filed identity.","Check the original signature, locality, and a contemporary work record.",("slattengren",)),
    SLAUTA:("Michael Slauta",H,TEMPORAL,SLAUTA_ID,"Find the Quartermaster assignment and OSS transfer orders and the original statement of civilian work.",("slauta",)),
    (431,37):("Robert K Slaven",H,TEMPORAL,"The exact card supplies an Army intake date, not a verified civilian trade or workplace.","Find the original occupation statement and first appointment orders.",()),
    (431,38):("Joseph W Slavin",H,TEMPORAL,"The exact Army card gives a pressman and plate-printer group, not a particular shop or job title. Michael is a separate record.","Locate a signed work statement and military posting orders.",("chronology",)),
    (431,39):("Michael Slavin",H,TEMPORAL,"The exact record is reserve entry with a residual mechanics and repair category, not an activation date or named employer. Joseph W is separate.","Find the actual workplace, reserve activation and earliest OSS assignment.",()),
    (431,40):("Margaret K Sleder",U,ARCHIVE,"No independently corroborated earlier workplace was tied to this initialized filing.","Find the signed name, prior work statement and earliest appointment.",()),
    SLEPICKA:("Edward L Slepicka",H,TEMPORAL,SLEPICKA_ID+" The Army civilian student code identifies no school.","Verify the signed middle name and the first duty orders or school record.",()),
    SLESICKI:("Andrew J Slesicki",H,ARCHIVE,"The exact card is dated June 1946, after formal OSS. Its civilian code does not establish earlier work or wartime service.","Find the original wartime appointment and prior work record before using the later card for anything beyond identity.",("chronology",)),
    SLETTA:("Conrad H Sletta",H,TEMPORAL,"The protected Army match gives an aircraft-construction category. The obituary places high school before Army service. Neither identifies an aircraft employer.","Locate an actual production employer and dated orders.",("sletta",)),
    (431,44):("Robert L Sliker",H,TEMPORAL,"The exact Army card records a miscellaneous-products manufacturing category; neither a factory nor a precise product is named.","Check original work history and first assignment orders.",()),
    (431,45):("George S Slining",U,ARCHIVE,"No independent record ties the initialized spelling to a dated workplace.","Obtain the signed name and civilian or service history.",()),
    (431,46):("Edward Sliwa",U,ID,"The exact protected comparison missed; a literal Army lead does not identify the printed person. Joseph R is separate.","Check the original field and signed name against independent records.",()),
    (432,1):("Joseph R Sliwa",H,TEMPORAL,"The exact Army intake predates formal OSS, and the trade category is cooks outside private households. No employer or COI connection is documented.","Check signed work and first assignment records; keep Edward separate.",("chronology",)),
    (432,2):("Ruth C Sloan",U,ARCHIVE,"No independently linked early workplace was identified. Namesakes and adjacent Sloan filings are not a bridge.","Find the signed name and dated work statement.",()),
    (432,3):("William F Sloan",U,ID,"Six literal-name Army leads lack an eligible protected linkage or another corroborating identifier.","Locate the signed full name, branch and a separately corroborating record.",()),
    SLOANE:("Albert J Sloane",H,TEMPORAL,"The exact card records a civilian photographers category. A name in a photographic finding aid without matching dates or other identifiers does not name his earlier employer.","Find a dated signed photograph or studio record and original service orders.",()),
    SLOCKBOWER:("Lee A Slockbower","probable",TEMPORAL,SLOCKBOWER_ID,"Retrieve the earlier railway records and at least one independent match before linking them; check original Army and OSS assignment orders.",("drew38","drew41","rail")),
    CAPT:("F A Slocum",U,ID,"The printed Capt does not establish the branch, full name or a connection to Tokutaro N Slocum.","Identify the officer from original commission or staffing records; do not copy the other Slocum career.",()),
    SLOCUM:("Tokutaro N Slocum","confirmed",OCC,SLOCUM_ID,
            "Look for original school and payroll records and the dated OSS personnel action; do not infer a last civilian employer.",
            ("nd","densho","nps","wra")),
    (432,8):("Otto Sloss",U,ID,"The exact protected Army comparison missed. No earlier workplace independently linked to the printed name was established.","Verify the field, full name and dated work or posting record.",()),
    (432,9):("Priscilla Sloss",U,ARCHIVE,"The distinctive name alone does not establish an earlier affiliation. Otto's record is separate.","Recover the signed name, earliest workplace and first appointment.",()),
    SLOTKIN:("A N Slotkin",H,TEMPORAL,SLOTTING,"Check earlier school records and Army activation and OSS orders before assigning a school or predecessor.",("slotkin-later",)),
    (432,11):("Harold M Slott",U,ARCHIVE,"The initialized name and independent variants do not establish a dated earlier employer.","Locate the signed full name and pre-OSS work statement.",()),
    SLOVIC:("James J Slovic",H,TEMPORAL,"The exact Army card gives a student category in 1945 without naming a school. The date does not prove when he entered OSS.","Find enrolment records and compare intake, posting and OSS dates.",()),
}
CARDS = {
    (431,37):("name_agrees","300442","999",ENTRY,None,None),
    (431,38):("name_agrees","270141","448",ENTRY,173,"Pressmen and plate printers"),
    (431,39):("name_agrees","011242","583",RES,175,"Mechanics and repair workers, not elsewhere classified"),
    SLEPICKA:("surname_given_only","180144","992",ENTRY,304,"Student category; school not identified"),
    SLESICKI:("name_agrees","170646","050",ENTRY,None,None),
    SLETTA:("name_agrees","120644","703",ENTRY,174,"Aircraft construction occupations, not elsewhere classified"),
    (431,44):("name_agrees","291243","513",ENTRY,174,"Manufacture of miscellaneous products"),
    (432,1):("name_agrees","240941","226",ENTRY,172,"Cooks, except private family"),
    SLOANE:("name_agrees","201243","056",ENTRY,171,"Photographers"),
    SLOTKIN:("name_conflict","300942","031",RES,171,"Secondary-school teachers and principals"),
    SLOVIC:("name_agrees","030445","992",ENTRY,304,"Student category; school not identified"),
}
PADDED = {SLAUTA,SLOCKBOWER,SLOCUM}
MISSES = {(431,46),(432,8)}
LITERALS = {SLAUTA:1,(431,37):1,(431,38):1,(431,39):2,SLESICKI:1,SLETTA:1,(431,44):1,(431,46):1,
            (432,1):1,(432,3):6,SLOANE:2,SLOVIC:1}


def verify(db,archive,wwi_roster):
    rows=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in rows]==[
        (*pos,d[0],"Capt" if pos==CAPT else "","","230/86/40/07") for pos,d in ROWS.items()]
    ids,diag=plan(db,431,432,True)
    chosen={k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert len(chosen)==16 and set(chosen.values())==CARDS.keys() | PADDED | MISSES
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==(
        "seven_digit_zero_padded_lead" if pos in PADDED else "exact_eight_digit") for k,pos in chosen.items())
    actual={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=chosen.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in actual
            actual[pos]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if pos==SLOTKIN:
                surname,given,middle=_tokens(card.army_name)
                assert (surname,given[0],middle[0])==("SLOTKIN","A","N")
            elif pos==SLEPICKA:
                assert _tokens(card.army_name)==["SLEPICKA","EDWARD"]
    assert actual=={pos:fields[:4] for pos,fields in CARDS.items()}
    counts={}
    for i in range(0,len(rows),12):
        probes={f"{pg}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,z))))),v,True)
                for pg,r,_,_,_,_,s,f,m,z,v in rows[i:i+12]}
        for k,hit in scan_name_leads_bounded(archive,probes).items():
            assert not hit.saturated
            if hit.leads:
                counts[tuple(map(int,k.split(":")))]=len(hit.leads)
    assert counts==LITERALS
    page_text=subprocess.check_output(["pdftotext","-f","195","-l","195","-layout",str(wwi_roster),"-"],text=True)
    wwi=re.search(r"SLOCUM, TOKUTARO NISHIMURA\.\s+Army number\s+([0-9., ]+);",page_text)
    assert wwi and re.sub(r"\D","",wwi[1])==next(row[-1] for row in rows if tuple(row[:2])==SLOCUM)
    assert "occupation, student" in page_text[wwi.end():wwi.end()+400]


def roles(pos):
    if pos==SLAUTA:
        return [result("quartermaster","U.S. Army Quartermaster Corps","Quartermaster officer; wartime administrative and supply work",
            "military_assignment","medium",A,"Described for 1944; OSS sequence unknown",OPEN,
            "The Army's official Quartermaster history names Michael Slauta in earlier documented wartime Quartermaster work.",
            "This history is not an OSS transfer or proof of an earlier civilian employer.",("slauta",))]
    if pos==SLOCKBOWER:
        return [result("drew","The Drew Acorn","Business staff, campus newspaper","professional_affiliation","medium",B,
            "October 1938 masthead, appointment dates unknown",EARLY,
            "The October 6, 1938 Drew Acorn masthead lists Lee A. Slockbower on the student newspaper's business staff.",
            "Campus participation is not payroll employment or confirmation of the separate railway lead.",
            ("drew38",),("drew41",),location=("Madison","New Jersey","United States"))]
    if pos==SLOCUM:
        return [
            result("minnesota","University of Minnesota","Student; graduation reported","student","medium",B,
                "Before later law study and 1918 induction; no degree year established",EARLY,
                "Densho reports that Tokutaro Slocum graduated from the University of Minnesota before his Columbia studies.",
                "The original registrar record has not been inspected; education is not employment.",("densho",),("nd",)),
            result("columbia","Columbia University","Law student before Army service","student","medium",B,
                "Left for World War I service; enrolment dates and degree not established",EARLY,
                "Densho identifies law studies at Columbia before World War I service. The state roster independently identifies student status.",
                "No law degree, legal practice, or salaried university role is inferred.",("densho",),("nd",)),
            result("army","Battery B, 338th Field Artillery","Army service after World War I induction","military_assignment","confirmed",A,
                "Induction February 18; service in the battery through April 1, 1918",EARLY,
                "The North Dakota roster records February 18, 1918 induction and Battery B, 338th Field Artillery service through April 1.",
                "These World War I records do not establish a later employer or OSS predecessor.",("nd",),end="1918-04-01"),
            result("army","Company M, 328th Infantry","Army service; later battalion sergeant major","military_assignment","confirmed",A,
                "Company after April 1918; discharge June 3, 1919",EARLY,
                "The state roster places Slocum in Company M, 328th Infantry after the battery and dates his discharge to June 3, 1919.",
                "Earlier military assignment, not an immediate transfer to OSS.",("nd","densho"),end="1919-06-03"),
            result("jacl","Japanese American Citizens League","Citizenship campaign organizer and lobbyist","professional_affiliation","high",B,
                "Campaign in the early 1930s; legislation enacted in June 1935",EARLY,
                "The National Park Service study identifies Slocum as a lobbyist for the JACL-backed veterans' citizenship campaign.",
                "Campaign funding does not establish a paid staff appointment. This work is separate from his later JACL chair role.",
                ("nps","densho")),
            result("rafu","Rafu Shimpo","Editorial board participant","professional_affiliation","high",B,
                "Prewar editorial context; board tenure and compensation unverified",EARLY,
                "The National Park Service history identifies Tokie Slocum as an editorial board participant at Rafu Shimpo.",
                "The study does not establish a payroll job, exact tenure or an OSS transfer.",("nps",),
                location=("Los Angeles","California","United States")),
        ]
    if pos not in CARDS or pos==SLESICKI:
        return []
    _,dt,_,layout,page,label=CARDS[pos]
    event="Enlisted Reserve Corps entry" if layout==RES else "Army intake"
    timing=("Reserve entry does not date active duty or OSS service." if layout==RES else
            "The record predates formal OSS; the date does not show a first posting, transfer or COI affiliation."
            if pos in {(431,37),(431,38),(432,1)} else "This card dates Army intake, not the first permanent posting or OSS transfer.")
    more=("chronology",) if pos in {(431,37),(431,38),(432,1)} else ()
    out=[result("army","U.S. Army",f"{event}; first posting not established","military_assignment","high",A,
                "Dated card event only",EARLY if pos==(431,38) else OPEN,
                f"The protected-field match records {event} on {historical_entry_date(dt)}.",
                timing,("army","tech"),more,start=historical_entry_date(dt))]
    if label:
        out.append(result(None,None,label,"student" if page==304 else "unknown","medium",A,"Civilian category on dated card",
                          OPEN,f"The Army civilian code gives {label.lower()}.",
                          "This category does not name a workplace, specific duties, school or dates of civilian work.",
                          ("army",f"code{page}")))
    return out


def docs(pg,p,old):
    idx,army,tech,code=official()
    out=[
        dict(index_doc(idx,p,pg,35 if pg==431 else 1,BOX),locator=f"Printed p. {pg}; Box 718; protected fields withheld"),
        dict(army,key=p+"army",locator=f"Box 718 protected comparisons, printed p. {pg}; not a named-employer source"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; Army entry and civilian grouping fields"),
    ]
    for n in ((173,174,175,304) if pg==431 else (171,172,304)):
        out.append(dict(code,key=p+f"code{n}",stable_url=code["stable_url"]+f"#page={n}",
                        locator=f"PDF image {n}; Army civilian occupation groups"))
    src={v["key"]:v for b in old for v in b["sources"]}
    aliases={431:{"slauta":"army-history-slauta-b883","sletta":"mankato-sletta-b883"},
             432:{"drew41":"drew-acorn-slockbower-b884","densho":"densho-slocum-b884"}}[pg]
    for k,v in aliases.items():
        row=dict(src[v],key=p+k)
        if k=="densho":
            row["stable_url"]="https://encyclopedia.densho.org/Tokutaro%20Slocum?format=api"
        if k=="drew41":
            row["stable_url"]+="#page=2"
        out.append(row)
    rows={431:[
        ("slattengren","https://conservancy.umn.edu/server/api/core/bitstreams/8ba2f769-02bd-4bae-92c3-0d1427af5f62/content#page=19",
         "University Farm News","University of Minnesota","University of Minnesota Digital Conservancy","1949-10-06",
         "PDF image 19; postwar same-name lead, not evidence of earlier employment",B),
    ],432:[
        ("nd","https://www.veterans.nd.gov/sites/www/files/documents/resource/S_0.pdf#page=195",
         "Soldiers, Sailors and Marines: Tokutaro Nishimura Slocum",
         "State of North Dakota","North Dakota Department of Veterans Affairs",None,
         "Printed p. 2993, image 195; full name, Army assignments and matching protected field",A),
        ("nps","https://www.npshistory.com/publications/manz/hrs/chap9.htm",
         "Manzanar National Historic Site: Historic Resource Study, chapter 9","National Park Service",
         "National Park Service, archived reproduction",None,"JACL citizenship campaign and Rafu Shimpo editorial board",B),
        ("wra","https://encyclopedia.densho.org/sources/en-denshopd-i226-00022-1/",
         "Tokutaro Slocum in front of the Japanese American Citizens League headquarters","War Relocation Authority",
         "Bancroft Library, via Densho","1942-04-11","WRA B-56; identification, place and date only; not proof of employment or tenure",A),
        ("drew38","https://digitalcollections.drew.edu/DHSI/TheAcorn/1938/19381006-reduce.pdf#page=2",
         "The Drew Acorn, October 6, 1938","Drew University student newspaper","Drew University Digital Collections","1938-10-06",
         "Image 2, left column masthead; full name and Business Staff heading visually checked",B),
        ("rail","https://www.lhry.org/employees","Erie Railroad Orange Branch: employees",None,
         "Liberty Historic Railway",None,"Lee A. Slockbower, 1929 roster cited; identity not established",C),
        ("slotkin-later","https://files.eric.ed.gov/fulltext/ED029681.pdf#page=7",
         "Kindergarten workshop reports: editorial credit","New York City Board of Education",
         "ERIC, U.S. Department of Education",None,"Image 7; later Aaron N. Slotkin editorial credit, not evidence of a wartime school",A),
    ]}[pg]
    rows.append(("chronology","https://www.archives.gov/research/military/ww2/oss","OSS Records","National Archives",
                 "National Archives",None,"History: COI, OSS formation and dissolution",A))
    return out+[source(p+k,url,title,author,pub,date,loc,q) for k,url,title,author,pub,date,loc,q in rows]


def revise(batch,old,pg,p):
    def add(kind,key,**changes):
        prior,=(v for b in old for v in b[kind] if v["key"]==key)
        item=dict(prior,**changes)
        batch[kind].append(item)
        return item

    def links(*keys,context=()):
        return ([dict(source_key=p+k) for k in keys]+
                [dict(source_key=p+k,support_type="context_only") for k in context])

    if pg==431:
        for key,n,support in (("identity-edward-slepicka-b883",SLEPICKA,"army"),
                              ("identity-michael-slauta-b883",SLAUTA,"slauta")):
            note=ROWS[n][3]
            add("claims",key,identity_match_assessment=note,match_notes=note,sources=links("index",support))
        return
    add("claims","identity-aaron-slotkin-b884",identity_match_assessment=SLOTTING,match_notes=SLOTTING,
        sources=links("index","army",context=("slotkin-later",)))
    add("claims","identity-lee-slockbower-b884",identity_match_assessment=SLOCKBOWER_ID,match_notes=SLOCKBOWER_ID,
        sources=links("index","drew38","drew41",context=("rail",)))
    identity=add("claims","identity-tokutaro-slocum-b884",claim_confidence="confirmed",
        identity_match_assessment=SLOCUM_ID,match_notes=SLOCUM_ID,
        evidence_paraphrase="The printed index and World War I roster share the protected identifier. Densho independently identifies later OSS service.",
        sources=links("index","nd","densho",context=("wra",)))
    add("affiliations","slocum-jacl-b884",organization_key=p+"jacl",identity_confidence="confirmed",
        start_date=None,end_date=None,date_precision="Wartime leadership before spring 1942 removal; exact appointment and end dates unknown",
        research_notes="Distinct from earlier citizenship campaigning. A War Relocation Authority photograph establishes presence at JACL headquarters in April 1942, not pay or dates of office.")
    add("claims","jacl-tokutaro-slocum-b884",identity_match_assessment=SLOCUM_ID,match_notes=SLOCUM_ID,
        evidence_excerpt=None,evidence_paraphrase="Densho describes his renewed Southern California JACL leadership. A dated War Relocation Authority photograph independently identifies him at JACL headquarters.",
        temporal_assessment="Activities predate later OSS work, but do not date tenure, compensation or immediate transfer.",
        sources=links("densho",context=("wra","nps")))
    conflict="The North Dakota World War I roster records 1894; Densho reports 1895. The protected match and full name agree, and no birth year is selected from this disagreement."
    batch["claims"].append(dict(key=p+"slocum-birthyear-conflict",person_id=identity["person_id"],claim_type="identity",
        claim_text="Two records give different birth years for Tokutaro Slocum.",evidence_paraphrase=conflict,
        temporal_assessment=conflict,identity_match_assessment=SLOCUM_ID,match_notes="The original protected match supports identity independently of the birth year.",
        source_quality=A,claim_confidence="conflicting",publication_status="conflicting",sources=links("nd","densho")))


def build(db,archive,wwi_roster,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes start.")
    db.row_factory=sqlite3.Row
    verify(db,archive,wwi_roster)
    old=[load_old(f) for f in ("evidence-page431-skurla-sliwa-review_batch-883_2026-10-17.json",
                              "evidence-page432-sliwa-small-review_batch-884_2026-10-18.json")]
    reviewer="Before OSS: Box 718 documentary review"
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=PREFIX+"v1",reviewer=reviewer,**{k:[] for k in fields})
    for pg in (431,432):
        p=PREFIX+f"p{pg}-"
        extras={431:(("quartermaster","66963819-ea87-5a6c-9410-638d7d46882c"),),
                432:(("drew","f674cd69-618a-522d-acfe-48b0333ce2e1"),("minnesota","a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1"),
                     ("columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5"),("jacl","91a81994-284a-5bd9-9de2-9b20fb7f6e18"),
                     ("rafu","5aea30dc-42b3-5244-a175-c4e9730a3567"))}[pg]
        orgs=[existing_org(db,p+k,oid) for k,oid in (("army",ARMY_ID),*extras)]
        cases={r:(name,BOX,"completed" if (pg,r)==SLOCUM else ARCHIVE,1,identity,status,None,why,
                  f"Box {BOX}: {follow}",refs,roles((pg,r))) for (g,r),(name,identity,status,why,follow,refs) in ROWS.items() if g==pg}
        b=assemble(db,started,completed,docs(pg,p,old),orgs,cases,prefix=p,reviewer=reviewer,page=pg,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            pos=(pg,r)
            name,_,_,why,_,refs=ROWS[pos]
            a.update(query_variant_type="box718_documentary_review",
                     query_text=f'"{name}" ("Office of Strategic Services" OR "OSS" OR wartime) earlier work and affiliation; '
                     "printed index, protected Army comparison, literal-name and documentary-source review."
                     +(" References: "+", ".join(refs)+"." if refs else ""),
                     rejection_reasons=why,candidate_sources_rejected=max(0,LITERALS.get(pos,0)-int(pos in CARDS))
                     +int(pos in {SLOCKBOWER,SLOANE,SLOTKIN,(431,35)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,old,pg,p)
        for k in fields:
            out[k].extend(b[k])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("wwi-roster",Path),("started",str),("completed",str)):
        parser.add_argument("--"+field,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.wwi_roster,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
