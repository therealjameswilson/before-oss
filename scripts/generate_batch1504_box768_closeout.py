"""Reconcile Box 768's documented employers with distinct wartime transitions."""
import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 768, "2026-12-07", "b1504-box768-"
OUT = ROOT / f"research/evidence-box768-closeout_batch-1504_{DATE}.json"
OLD = "evidence-page462-ivan-m-tchok-to-harry-m-templeton-review_batch-944_2026-10-28.json"
AMB, CON, CF, DOC, VERIFIED = ("ambiguous","conflicting","conflicting_sources","documented_prewar_employer_found","verified_employer_found")
TEIL = ("The 1935 and January 1936 trade press calls Teilhet a radio account executive at N. W. Ayer & Son "
        "in San Francisco, and the June 1936 issue identifies him as Pacific Coast copy chief there. A radio "
        "encyclopedia describes earlier Forum writing that overlapped Ayer work. Stanford separately dates "
        "teaching to 1941–42; neither record establishes the last civilian role or a signed OSS transition.")
INA = ("Ohio State's records distinguish a graduate assistantship proposed from October 1937, a 1938 assistant "
       "listing, and the instructor title documented by July 1939. The October 1942 trustees' minutes grant "
       "one year of leave effective October 1 specifically for OSS Research and Analysis. The later article "
       "independently links the sociologist and OSS service. Leave is not resignation or proof of when she returned.")
TEB = ("The French resistance association describes a Léon Téboul lead. No signature, name bridge or "
       "personnel-file evidence connects that case to the indexed Leo Teboul; do not attribute the candidate's service.")
TELL = ("Yale lists 1941–45 Army records for Aram H. Tellalian Jr. The folder's span is not a posting or a link "
        "to the OSS index. Earlier civic references need to distinguish the same-name generation; the later "
        "law firm is not pre-OSS evidence.")
TECHTMANN = ("The protected-field Army card disagrees on name. The archived comparison is a conflict, not "
            "evidence of Techtmann's Army accession or civilian occupation.")
PIN = {
    (462,26):("name_agrees","1942-04-30","306",ENTRY),
    (462,28):("name_conflict","1942-10-07","581",ENTRY),
    (462,30):("name_agrees","1943-03-17","992",ENTRY),
    (462,40):("name_agrees","1942-07-08","736",ENTRY),
    (462,41):("name_agrees","1943-04-19","957",ENTRY),
    (462,42):("name_agrees","1943-05-14","401",ENTRY),
    (462,44):("name_agrees","1943-06-09","992",ENTRY),
}
HITS = {(462,r):n for r,n in {25:4,26:1,30:1,32:1,40:1,41:1,42:1,44:4,46:1}.items()}
OCCS = {
    26:("clyde-v-teasdale-b944","General farmer"),
    30:("william-s-teeter-b944","Student"),
    40:("rennie-l-tellia-b944","Chauffeurs and drivers, bus, taxi, truck, and tractor"),
    41:("dominic-l-telloni-b944","Laundering, cleaning, dyeing, and pressing occupations"),
    42:("joseph-g-temolo-b944","Baker"),
    44:("george-h-temple-b944","Student"),
}

def occupation_note(r):
    return (f"The exact nonshared Army card dates accession to {PIN[462,r][1]} and records "
            f"{OCCS[r][1]}. It names no civilian employer or school and does not date an OSS transfer.")

ROWS = {
    (462,25):("John Teague",U,ARCHIVE,U,ID,"Four literal Army leads do not identify this unnumbered common-name filing.","Find the complete name and two independent corroborating service or work details."),
    (462,26):("Clyde V Teasdale",H,OCC,H,OCC,occupation_note(26),"Find the named farm or ownership evidence and individually dated Army posting."),
    (462,27):("Leo Teboul",AMB,ID,AMB,ID,TEB,"Compare signed original names and independent date and service markers."),
    (462,28):("William J Techtmann",CON,CF,CON,CF,TECHTMANN,"Check signed original identity and protected-field evidence; no occupation transfer."),
    (462,29):("Pete Tedeschi",U,ARCHIVE,U,ARCHIVE,"No independently linked earlier role; do not silently expand Pete to a more formal name.","Inspect the signed name and former employment statement."),
    (462,30):("William S Teeter",H,OCC,H,OCC,occupation_note(30),"Find the actual institution and any separate paid employment."),
    (462,31):("Mary E Teichgraeber",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier workplace found for the indexed spelling.","Locate the signed full name and dated application."),
    (462,32):("Kate Teichner",U,ARCHIVE,U,ID,"One literal Army lead does not resolve the protected-field type or connect a prior role.","Verify the original field and signed work history."),
    (462,33):("Gudrun I Teigen",U,ARCHIVE,U,ARCHIVE,"No independently linked former workplace; do not infer nationality or branch from the name.","Seek signed original and independently dated work."),
    (462,34):("Darwin L Teilhet",H,DOC,H,DOC,TEIL,"Find earliest wartime appointment, any intervening advertising or writing contracts, and actual Stanford exit."),
    (462,35):("Ina Telberg",H,DOC,"confirmed",VERIFIED,INA,"Check OSS reporting date and whether she later resumed the academic appointment; do not infer termination."),
    (462,36):("Anastos Telemachus",AMB,ID,AMB,ID,"The index prints Anastos as first name and Telemachus as last. Reversed order and Greek transliterations remain leads, not corrections.","Obtain signed original characters and independently dated identifiers."),
    (462,37):("Ruby D Telesca",U,ARCHIVE,U,ARCHIVE,"No independently linked early employer or assignment for the initialized filing.","Review the original appointment and prior work statement."),
    (462,38):("Aram H Tellalian",AMB,ID,AMB,ID,TELL,"Request Yale RU 902 box 38 folders 1–2 and compare dated service with the signed OSS file."),
    (462,39):("Clarence R Teller",U,ARCHIVE,U,ARCHIVE,"No corroborated earlier employer for this filing.","Require signed name and evidence beyond a literal surname match."),
    (462,40):("Rennie L Tellia",H,OCC,H,OCC,occupation_note(40),"Find an employer or individually dated driving work; distinguish from Telloni."),
    (462,41):("Dominic L Telloni",H,OCC,H,OCC,occupation_note(41),"Find the named establishment and specific role; do not attribute the Tellia record."),
    (462,42):("Joseph G Temolo",H,OCC,H,OCC,occupation_note(42),"Find the bakery or other employing establishment."),
    (462,43):("Fay W Temple",U,ARCHIVE,U,ARCHIVE,"No corroborated early role for the initialized printed name.","Find the full name and signed work evidence."),
    (462,44):("George H Temple",H,OCC,H,OCC,occupation_note(44),"Identify actual school and distinguish enrollment, work and Army dates."),
    (462,45):("Lucille E Temple",U,ARCHIVE,U,ARCHIVE,"Prior checks and the new Army screen did not establish earlier work for this filing.","Inspect the original file for signed names, appointment and former employer."),
    (462,46):("Harry M Templeton",U,ARCHIVE,U,ID,"One literal Army lead does not identify the filing or any earlier work.","Check the signed full name and independently dated history."),
    (463,1):("Kenneth S Templeton",U,ARCHIVE,U,ARCHIVE,"No independently established earlier employer or assignment.","Seek signed original and dated prior records."),
    (463,2):("Richard Temposky",U,ARCHIVE,U,ID,"The exact protected-field comparison misses; no separate name or work bridge is established.","Confirm the original field type and check signed records."),
}


def verify(db, archive):
    rows = db.execute("""
        SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
               s.archive_location,p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,
               s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.box_number=? ORDER BY 1,2
    """,(BOX,)).fetchall()
    if len({x[8] for x in rows}) != 24 or [x[:7] for x in rows] != [
        (*pos,v[0],"","","230/86/41/07",v[1]) for pos,v in ROWS.items()
    ]:
        raise ValueError("Box 768 original print or prior linkage changed.")
    pos = {x[7:9]:x[:2] for x in rows}
    plans, scoped = {}, {}
    for page in (462,463):
        prepared, info = plan(db,page,page,True)
        scoped.update({pos[k]:v for k,v in info.items() if k in pos})
        for k,vals in prepared.items():
            for v in vals:
                if (v.source_record_id,v.person_id) in pos:
                    plans.setdefault(k,[]).append(v)
    if set(scoped) != set(PIN)|{(463,2)} or any(
        v["shared_identifier"] or v["comparison_basis"]!="exact_eight_digit" for v in scoped.values()
    ):
        raise ValueError("Box 768 protected-field plan changed.")
    cards = _verified_scan(archive,plans,ARMY_BULK_SHA256)[0]
    if Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                c.occupation_code,c.card_layout) for c in cards) != Counter((r,*v) for r,v in PIN.items()):
        raise ValueError("Box 768 pinned Army results changed.")
    literal = scan_name_leads_bounded(archive,{
        x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True) for x in rows
    })
    if any(v.saturated for v in literal.values()) or {r:len(v.leads) for r,v in literal.items() if v.leads}!=HITS:
        raise ValueError("Box 768 literal comparison counts changed.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old = [load_old(OLD)]
    idx, army, tech, codes = official()
    docs = [dict(idx,key=P+k,stable_url=idx["stable_url"]+f"#page={p}",
                 archival_identifier="RG 226, Entry A1-224, Box 768",locator=f"Printed p. {p} {loc}; visually checked.")
            for k,p,loc in (("index",462,"rows 25–46"),("index-463",463,"rows 1–2"))]
    docs.extend([
        dict(army,key=P+"army",locator="Box 768 remaining Army accession, conflict and literal comparison evidence."),
        dict(tech,key=P+"tech",locator="PDF images 44–46; Army-accession and civilian category field documentation."),
        dict(codes,key=P+"codes",locator="Historical civilian categories 306, 401, 736, 957 and 992."),
    ])
    for key,original,anchor in (
        ("stanford","stanford-journalism-teilhet-b944",None),("ebsco","ebsco-teilhet-b944",None),
        ("osu-1938","ohio-state-trustees-telberg-1938-b944",167),("listener","nz-listener-telberg-1949-b944",None),
    ):
        d = dict(prior_item(old,"sources",original),key=P+key)
        if anchor:
            d["stable_url"] += f"#page={anchor}"
        docs.append(d)

    osu = "https://trustees.osu.edu/sites/default/files/documents/"
    osu_org = "The Ohio State University"
    for key,url,title,date,loc in (
        ("osu-1937",osu+"2018/12/1937-38.pdf#page=112","Ohio State trustees' minutes, October 11, 1937","1937-10-11",
         "PDF image 112, printed p. 110; sociology graduate assistant appointment listed effective October 1."),
        ("osu-assistant",osu+"2018/12/1938-40.pdf#page=80","Ohio State trustees' minutes, October 10, 1938","1938-10-10",
         "PDF image 80, printed p. 78; Telberg is styled Assistant; the adjacent Instructor is a different person."),
        ("osu-instructor",osu+"2018/12/1938-40.pdf#page=334","Ohio State trustees' minutes, July 10, 1939","1939-07-10",
         "PDF image 334, printed p. 27; lists Ina Telberg as an Instructor in Sociology."),
        ("osu-degrees",osu+"2018/11/archived_minutes_1940-1943.pdf#page=586","Ohio State trustees' minutes, June 15, 1942","1942-06-15",
         "PDF images 585–586; Ph.D. list and Telberg's Wittenberg A.B. and Western Reserve M.A."),
        ("osu-leave",osu+"2018/11/archived_minutes_1940-1943.pdf#page=718","Ohio State trustees' minutes, October 11, 1942","1942-10-11",
         "PDF image 718, printed p. 65; instructor approved unpaid leave effective October 1 for OSS Research and Analysis."),
    ):
        docs.append(source(P+key,url,title,"Ohio State University Board of Trustees",osu_org,date,loc,A))
    for key,url,title,date,loc in (
        ("ayer-1935","https://www.worldradiohistory.com/Archive-All-BC/FMedia/Broadcasting-Magazine/BC-1935/1935-07-01-BC.pdf#page=96",
         "Broadcasting, July 1, 1935","1935-07-01","PDF image 96, trade notices; named radio account executive."),
        ("ayer-jan","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1936/1936-01-15-BC.pdf#page=36",
         "Broadcasting, January 15, 1936","1936-01-15","PDF image 36, trade notes; continuing named role as radio account executive."),
        ("ayer-jun","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1936/1936-06-01-BC.pdf#page=57",
         "Broadcasting, June 1, 1936","1936-06-01","PDF image 57, Agencies and Representatives; named Pacific Coast copy chief."),
        ("ayer-dir","https://www.worldradiohistory.com/Archive-BC-YB/1935/1935-BC-YB.pdf#page=100",
         "1935 Broadcasting Yearbook","1935","PDF image 100; directory places Teilhet in N. W. Ayer's San Francisco office."),
    ):
        docs.append(source(P+key,url,title,None,"Broadcasting / World Radio History (digital copy)",date,loc,C))
    docs.extend([
        source(P+"radio","https://www.worldradiohistory.com/Archive-BC-YB/2004-Radio-Encyclopedia/Encyclopedia-Vol-1.pdf#page=456",
            "Encyclopedia of Radio: Critics",None,"Encyclopedia of Radio / World Radio History (digital copy)",None,
            "PDF image 456, printed p. 416; Forum writing and radio production at Ayer.",C),
        source(P+"forum","https://www.unz.com/print/Forum-1933apr/","The Forum, April 1933",None,"The Forum (digital issue index)","1933-04",
            "Contents list; Radio Reviews credited to Cyrus Fisher. The encyclopedia supplies the name bridge.",C),
        source(P+"reserve-thesis","https://case.edu/ech/articles/b/birdtown","Birdtown",None,
            "Case Western Reserve University, Encyclopedia of Cleveland History",None,
            "Bibliography cites Ina Telberg's 1932 Western Reserve master's thesis.",B),
        dict(source(P+"tellalian","https://ead-pdfs.library.yale.edu/2277.pdf#page=21",
            "Guide to the Cambodian Genocide Program, Yale University, Records","Yale University Library","Yale University Library",None,
            "PDF image 21, box 38 folders 1–2; 1941–45 Army records of Aram H. Tellalian, Jr.",B),archival_identifier="RU 902 b. 38 f. 1–2"),
        source(P+"teboul","https://mvr.asso.fr/teboul/","Teboul",None,"Mémoire Vive de la Résistance",None,
            "Names Léon Téboul; no evidence bridging the American index filing.",C),
    ])
    orgs = [prior_item(old,"organizations",k) for k in ("stanford-university-b944","ohio-state-university-b944")]
    army_id, = db.execute("SELECT organization_id FROM organizations WHERE canonical_name='United States Army'").fetchone()
    orgs.append(existing_org(db,P+"army-org",army_id))
    orgs.append(dict(orgs[1],key=P+"osu-org"))
    for key,name,kind,sector,city,region,note in (
        ("ayer","N. W. Ayer & Son, Inc.","advertising agency","advertising_and_public_relations",None,None,
         "Contemporary name; San Francisco is the documented branch for Teilhet, not the firm's headquarters."),
        ("forum-org","The Forum","magazine","journalism_and_media",None,None,
         "Authored radio reviews; no salaried editor or permanent employment inferred."),
        ("wittenberg","Wittenberg College","college","academia_and_research","Springfield","Ohio",
         "Ohio State's degree list names the historical college. Degree evidence only."),
        ("reserve","Western Reserve University","university","academia_and_research","Cleveland","Ohio",
         "Preserve historical institutional name, separate from a modern successor. Graduate study only here."),
    ):
        found = db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id LIMIT 1",(name,)).fetchone()
        orgs.append(existing_org(db,P+key,found[0]) if found else dict(key=P+key,canonical_name=name,historical_name=name,
            organization_type=kind,sector=sector,city=city,state_or_region=region,country="United States",normalization_notes=note))

    refs = {27:("teboul",),34:("stanford","ebsco","ayer-1935","ayer-jan","ayer-jun","ayer-dir","radio","forum"),
            35:("osu-1937","osu-1938","osu-assistant","osu-instructor","osu-degrees","osu-leave","listener","reserve-thesis"),
            38:("tellalian",)}
    by_page = {462:{},463:{}}
    for (p,r),(name,_,before,identity,status,note,follow) in ROWS.items():
        roles = []
        if p==462 and r in OCCS:
            day = PIN[p,r][1]
            roles.append(result("army-org","U.S. Army","Army accession; first posting unknown","military_assignment","medium",A,
                "Accession only; first posting and OSS transfer not established",OPEN,
                f"The exact concordant Army card dates accession to {day}.",note,("army","tech"),start=day))
        if r==34:
            roles.extend([
                result("ayer","N. W. Ayer & Son Inc.","Radio account executive; later Pacific Coast copy chief","employment","high",C,
                    "Radio executive observed July 1935 and January 1936; copy chief in June 1936; exact tenure not known",EARLY,
                    "Contemporary trade notices identify Teilhet as a radio account executive and later Pacific Coast copy chief in Ayer’s San Francisco office.",
                    TEIL,("ayer-1935","ayer-jan","ayer-jun","ayer-dir"),("radio",),field="named",
                    location=("San Francisco","California","United States")),
                result("forum-org","The Forum","Radio reviews contributor, also under Cyrus Fisher","professional_affiliation","medium",C,
                    "Reported 1932–34 series; example in April 1933",EARLY,
                    "The Encyclopedia of Radio identifies Teilhet’s Forum radio reviews and the Cyrus Fisher byline; the April 1933 issue lists that byline.",
                    "Authorship does not demonstrate that Forum was a salaried employer.",("radio","forum")),
            ])
        if r==35:
            roles.append(result("osu-org","The Ohio State University","Instructor in the Department of Sociology","employment","confirmed",A,
                "Listed as instructor in July 1939; unpaid leave effective October 1, 1942, specifically for OSS; not a termination",
                "explicit_immediate",
                "Ohio State trustees approved sociology instructor Ina Telberg’s unpaid leave, effective October 1, 1942, to join the OSS research staff.",
                INA,("osu-instructor","osu-leave","listener"),immediate=True,field="named",
                location=("Columbus","Ohio","United States")))
            for k,school,role,precision,support in (
                ("wittenberg","Wittenberg College","A.B. graduate","Prior degree listed in the 1942 Ohio State record; date not given",("osu-degrees",)),
                ("reserve","Western Reserve University","M.A. graduate","1932 master's thesis recorded; exact graduation day unknown",("osu-degrees","reserve-thesis")),
                ("osu-org","The Ohio State University","Ph.D. degree listed","June 1942 trustees' degree list; not an employment date",("osu-degrees",)),
            ):
                roles.append(result(k,school,role,"student","high",A,precision,EARLY,
                    f"Ohio State’s June 1942 degree record documents Telberg’s degree from {school}.",
                    "The educational credential is distinct from paid work and does not establish the dates of attendance.",support))
        context = ("army",)+refs.get(r,())+(("tech","codes") if (p,r) in PIN else ())+(("index-463",) if p==463 else ())
        variants = ["Darwin LeOra Teilhet","Cyrus Fisher"] if (p,r)==(462,34) else None
        by_page[p][r] = (name,BOX,before,14 if (p,r)==(462,45) else 1,identity,status,variants,note,"Box 768: "+follow,context,roles)

    b = assemble(db,started,completed,docs,orgs,by_page[462],prefix=P,page=462,access_date=DATE,
                 reviewer="Before OSS: Box 768 dated university leave, named trade employer and Army comparisons")
    second = assemble(db,started,completed,docs,orgs,by_page[463],prefix=P,page=463,access_date=DATE,reviewer=b["reviewer"])
    for field in ("affiliations","claims","person_updates","research_attempts"):
        b[field].extend(second[field])

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[
            dict(source_key=P+k,support_type="context_only") for k in context]

    def recite(key,note,timing,*support,context=(),**values):
        amend("claims",key,evidence_excerpt=None,evidence_paraphrase=note,match_notes=note,
            identity_match_assessment=note,temporal_assessment=timing,sources=cite(*support,context=context),**values)

    for r,(key,label) in OCCS.items():
        who,batch = key.split("-b")
        amend("affiliations",f"{who}-occupation-b{batch}",relationship_type="student" if r in {30,44} else "unknown",
            role_title=label,start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
            date_precision="Reported at Army accession; exact work or study dates not established.",research_notes=occupation_note(r))
        recite("occupation-"+key,occupation_note(r),"The Army date is not an employment or enrollment interval.",
            "army","codes",context=("tech",),claim_text=occupation_note(r))
        recite("identity-"+key,occupation_note(r),"Army date is accession only.","index","army",context=("tech",))
    recite("conflict-william-j-techtmann-army-b944",TECHTMANN,"No Army entry or occupation is attributable from this discrepant card.",
           "index","army",context=("tech",),claim_text=TECHTMANN)
    amend("affiliations","darwin-teilhet-stanford-b944",role_title="Instructor; Procedures in Advertising",
          date_precision="Stanford teaching list gives academic year 1941–42, not a dated OSS transition.",research_notes=TEIL)
    recite("prewar-darwin-teilhet-stanford-b944",TEIL,"Stanford dates the teaching separately; no departure or transfer date is established.",
           "stanford",context=("ayer-1935","ayer-jun","ebsco"))
    recite("identity-darwin-l-teilhet-b944",TEIL,"The cited trade and teaching records are earlier than documented wartime service.",
           "index","stanford","ayer-1935","ayer-jun","ebsco")
    amend("affiliations","ina-telberg-ohio-state-b944",role_title="Graduate assistant in sociology",
          occupation="Graduate assistant",identity_confidence="confirmed",start_date="1937-10-01",end_date=None,
          date_precision="An October 1937 appointment and January 1938 winter-quarter record; do not carry title into instructor years.",
          research_notes=INA)
    recite("prewar-ina-telberg-ohio-state-b944",INA,"Graduate assistant and instructor are dated separately; no graduate-assistant end date inferred.",
           "osu-1937","osu-1938",context=("osu-assistant","osu-leave"),
           claim_text="Ohio State trustees list Ina Telberg as a sociology graduate assistant in 1937 and in the 1938 winter quarter.")
    recite("identity-ina-telberg-b944",INA,"The university leave explicitly links the named instructor to OSS and gives its effective date.",
           "index","osu-leave","listener",context=("osu-degrees",),claim_confidence="confirmed",source_quality=A,
           publication_status="published",claim_text="Ohio State's trustees directly identify Ina Telberg's sociology appointment and leave for OSS.")
    for (p,r),u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_ = ROWS[p,r]
        priority, = db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"] = "high" if r in {27,28,36,38} else priority
        a.update(query_text=f'"{name}": Box 768 p. {p}/{r}; original index, bounded Army comparison and cited sources.',
                 query_variant_type="box768_documentary_review",rejection_reasons=note,candidate_sources_rejected=int(status in {ID,CF}))
    EvidenceBundle.model_validate(b)
    verify(db,archive)
    return b


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-archive",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    a=parser.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,a.army_archive,a.started,a.completed)
    a.output.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
