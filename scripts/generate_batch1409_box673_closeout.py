"""Recheck the 27 Box 673 filings and publish only attributable evidence."""

import argparse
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
from scripts.generate_batch1064_opening_bundle import ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1399_box663_closeout import revise

DATE, BOX, PAGE, P = "2026-12-05", 673, 407, "b1409-box673-"
OUT = ROOT / f"research/evidence-box673-closeout_batch-1409_{DATE}.json"
REVIEWER = "Before OSS: Box 673 faculty records, dated military context and protected identity review"
F,H,U,X,PR = "confirmed","high_confidence","unresolved","conflicting","probable"
ID,CONFLICT,DOC = "needs_identity_review","conflicting_sources","documented_prewar_employer_found"
SALOMON = ("The Leo Baeck collection explicitly includes material on the historian's OSS employment. "
           "The exact initialized name, academic field and Kenyon career agree with the MGH chronology. "
           "This does not identify his precise last duty before OSS.")
SALZ = ("The uncommon exact name and wartime civilian language-teaching chronology make this a plausible match. "
        "Vienna and Wisconsin sources agree on the scholar and discipline; neither links the scholar to the P-2 OSS filing.")
SALVAGE = ("The exact unshared index field and initialized name with suffix agree with the Army card. "
           "The New York State Military Museum roster separately identifies him in the 258th Field Artillery.")
ROWS = {
 4:("Paul D Sallee","CWO",U,ARCHIVE,(),"The comparison-only shortened index field misses; one initialized literal lead does not establish his warrant appointment or dates.","Obtain the signed warrant and early service chronology."),
 5:("Albert J Salmon Jr.","T-5",H,TEMPORAL,("code174",),"The complete nonshared field and name with suffix agree. The December 1942 card records reserve entry, not activation.","Locate the active-duty order, work history and earlier electrical workplace."),
 6:("Eileen D Salmonson","",U,ARCHIVE,(),"The initialized index name lacks a matched, dated appointment or earlier work source.","Find the signed appointment and original civilian career statement."),
 7:("John Salmonson","",U,ARCHIVE,(),"The uninitialized index name did not produce an independently matched earlier workplace.","Establish initials, dates and another identifier before assigning a candidate."),
 8:("Dagmar F Salo","",U,ARCHIVE,(),"The distinctive name and initial did not produce a source that also ties an earlier employer to this filing.","Verify names and earlier civilian affiliation in the signed papers."),
 9:("D G Salomon","P-5",U,ARCHIVE,(),"The initials do not identify Richard G. Salomon, nor do the two files show a verified family or identity link.","Look for the expanded name in the P-5 appointment; compare both files without merging them."),
 10:("Richard G Salomon","P-4",F,DOC,("lbi","mgh","schmidt","warburg-ref","gilbert"),SALOMON,"Find the original Kenyon wartime assignment and signed OSS appointment. Keep Kenyon and Bexley Hall distinct."),
 11:("Einar A Salonnen","CAF-1",U,ARCHIVE,(),"No independently matched wartime civilian appointment or earlier workplace verifies a different spelling.","Request the signed appointment and check spelling, chronology and geographic context."),
 12:("Neattie Salowitz","T-4",U,ARCHIVE,(),"The shorter printed field is not comparable to a full Army field; no literal card or independently dated civilian job establishes identity.","Check the original signed field and early career. Do not conflate nearby Salowitz filings."),
 13:("Tillie Salowitz","SGT",U,ID,(),"One literal wartime card has no comparable printed full field and no independent dated link to this filing.","Find the original field and a second independent link before using the card."),
 14:("Edward M Salter","T-4",U,ID,(),"One initialized Army lead lacks a printed field or another independent identifier; the rank alone is not sufficient.","Read the jacket for the original field, postings and civilian work."),
 15:("Edwin L Salter","PFC",U,ID,(),"The full printed field misses. The one initialized literal card has a substantially different field and no independent unit or date link.","Compare the signed field and earliest orders before attaching any Army occupation."),
 16:("Robert A Saltzstein","1ST LT",F,ARCHIVE,("saltzstein-obit",),"Earlier official evidence confirms the OSS identity. The obituary documents a 1934 Michigan graduation; a literal Army lead does not select an earlier position or commission date.","Find the dated commission and a 1934–wartime career statement. The later law practice is not an earlier employer."),
 17:("Joseph W Salvage Jr.","T-4",F,TEMPORAL,("nymuseum","code171"),SALVAGE,"Reconcile January federal service and the February Army card; find the original OSS orders and a named civilian employer."),
 18:("Angelo Salvaggio","PVT",X,CONFLICT,(),"The exact field yields a substantively different name on a 1946 card. Three literal leads do not independently link to the OSS record.","Check signed field and posting, and do not infer pre-OSS work from the postwar card."),
 19:("Steve Salvaggio","SGT",X,CONFLICT,(),"The exact field yields a substantively different Army name and the literal search misses. No signed variant links the two.","Check signed spelling, field and transfer papers; do not use the other card's occupation."),
 20:("Daniel Salvatore","S SGT",H,TEMPORAL,("code174",),"The exact unshared field selects one agreeing Daniel Salvatore card from two literal names. It dates Army entry, not the first assignment or employer.","Obtain early unit records and a source that names a driving employer."),
 21:("Joseph C Salvatore","PFC",X,CONFLICT,(),"The exact field yields a substantively different name; the literal initialized candidate differs by one digit and lacks a second bridge.","Check the jacket before interpreting the plausible alternative as a transcription error."),
 22:("Arlotta Salvatre","PVT",U,ARCHIVE,(),"No literal Army result or contemporaneous source supports normalizing the printed surname to Salvatore.","Retrieve the signed name and unit; do not assign the earlier work of a similarly named filing."),
 23:("Faling K Salvesek","SGT",X,CONFLICT,(),"The exact field yields a substantively different name. The literal initialized search did not turn up a matching card.","Inspect the original handwriting and service statement; do not publish the other person's occupation."),
 24:("Lily Salz","P-2",PR,ID,("vienna","uw43","uw44"),SALZ,"Compare biographical details and the preappointment employer in the original P-2 application; date OSS entry before assigning the University of Wisconsin."),
 25:("Ronzy N Salza","T-4",X,CONFLICT,(),"The exact field yields a substantively different name and the literal initialized search misses.","Obtain original surname, field and service chronology before selecting an Army or civilian record."),
 26:("Rafael L Salzmann","LT COL",U,ARCHIVE,(),"No reviewed source securely ties a wartime command or prewar position to this exact initialized filing. Similar surname correspondence is not identity evidence.","Find dated rank and branch documentation before attributing a military assignment or employer."),
 27:("Frances F Samagm","CAF-3",U,ARCHIVE,(),"No signed alternate spelling or independently matched civilian appointment was identified.","Inspect the original CAF-3 file, retaining Samagm as indexed until evidence supports another spelling."),
 28:("Terry Samapas","SGT",X,CONFLICT,(),"The exact field yields a substantively different name; no literal card securely connects this spelling to the other record.","Review signed name and field and date the pre-OSS posting separately."),
 29:("Chris J Samardzieh","M SGT",U,ARCHIVE,(),"The literal name search misses; no independently dated military orders establish an alias or earlier employer.","Verify signed names and any contemporaneous spelling variants; locate original military orders."),
 30:("Stefan U Samek","",U,ARCHIVE,("samek",),"The 1947–48 directory has the initialized name but cannot establish either identity or a pre-OSS job.","Find a separately identifying wartime record; withhold the later directory workplace."),
}
MISSES = {4,15}
CONFLICT_ROWS = {18,19,21,23,25,28}
CARDS = {
 5:("name_agrees","151242","497",RES),
 17:("name_agrees","030241","105",ENTRY),
 18:("name_conflict","080246","590",ENTRY),
 19:("name_conflict","051242","401",ENTRY),
 20:("name_agrees","140241","736",ENTRY),
 21:("name_conflict","210443","170",ENTRY),
 23:("name_conflict","090243","583",ENTRY),
 25:("name_conflict","011242","072",ENTRY),
 28:("name_conflict","090843","138",ENTRY),
}
LITERALS = {4:1,5:1,13:1,14:1,15:1,16:1,17:1,18:3,20:2,21:1}


def verify(db, archive):
    printed = db.execute("""SELECT source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE source_page=? AND box_number=? ORDER BY 1""",(PAGE,BOX)).fetchall()
    assert printed == [(r,*v[:2],"","230/86/40/01") for r,v in ROWS.items()]
    indexed,reviews = plan(db,PAGE,PAGE,True)
    selected = {k:v for k,v in reviews.items() if v["row"] in ROWS}
    assert {v["row"] for v in selected.values()} == set(CARDS)|MISSES
    assert {v["row"] for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"} == {4}
    assert not any(v["shared_identifier"] for v in selected.values())
    seen={}
    for card in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        if selected_row:=selected.get((card.source_record_id,card.person_id)):
            r=selected_row["row"]
            assert r not in seen
            seen[r]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen == CARDS
    probes = {str(r):NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
              for r,last,first,mi,suffix,field in db.execute("""SELECT source_row_number,last_name,first_name,
              middle_name_or_initial,suffix,serial_number_normalized FROM source_records
              WHERE source_page=? AND box_number=? ORDER BY source_row_number""",(PAGE,BOX))}
    first, second = list(probes.items())[:24], list(probes.items())[24:]
    results=scan_name_leads_bounded(archive,dict(first)) | scan_name_leads_bounded(archive,dict(second))
    assert {int(k):len(v.leads) for k,v in results.items() if v.leads} == LITERALS
    assert not any(v.saturated for v in results.values())
    assert results["15"].leads[0].digit_differences==6 and results["21"].leads[0].digit_differences==1


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,PAGE,4,BOX),locator="Printed p. 407, rows 4–30; Box 673"),
          dict(army,key=P+"army",locator="Exact and comparison-only fields and bounded literal-name probes; protected fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 45–46 and 48; entry, civilian categories and reserve layout")]
    for pg,label in ((171,"General office clerks"),(174,"Electricians; chauffeurs and drivers")):
        docs.append(dict(code,key=P+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {label}"))
    prior=json.loads((ROOT/"research/evidence-page407-salinger-salvesek-review_batch-834_2026-10-15.json").read_text())
    for ref,key in (("mgh","mgh-richard-salomon-b834"),("lbi","lbi-richard-salomon-b834"),("nymuseum","nysmm-salvage-b834")):
        row,=(d for d in prior["sources"] if d["key"]==key)
        docs.append(dict(row,key=P+ref))
    for ref,url,title,creator,publisher,date,locator,quality in (
      ("schmidt","https://hup.sub.uni-hamburg.de/oa-pub/de/catalog/download/112/ebook/580?inline=1#page=75","Das Staatsarchiv Hamburg im Nationalsozialismus","Sarah Schmidt","Hamburg University Press","2016","Printed p. 75, retirement and Avignon records project",C),
      ("warburg-ref","https://warburg.sas.ac.uk/sites/default/files/1934-1950%20A-Z.pdf#page=98","General Correspondence: 1934–1950","Warburg Institute","Warburg Institute",None,"PDF image 98; Richard Salomon row",B),
      ("gilbert","https://hist268.blogs.brynmawr.edu/files/2020/02/Gilbert.pdf#page=6","Desirable Elements: Refugee Scholars at Bryn Mawr","Felix Gilbert","Bryn Mawr College (digital copy)",None,"Printed pp. 82–83, names his concurrent teaching in 1937/38 and 1938/39",B),
      ("saltzstein-obit","https://www.washingtonpost.com/archive/local/1998/07/27/robert-a-saltzstein-washington-lawyer-dies-at-85/1adee8a4-f1cb-4cd5-8135-a5904ea4dd74/","Robert A. Saltzstein, Washington Lawyer, Dies at 85",None,"The Washington Post","1998-07-27","Career paragraphs: 1934 graduation and separate OSS and postwar careers",C),
      ("samek","https://www.sandiego.gov/sites/default/files/1947-48_part_4.pdf#page=144","San Diego and Coronado City Directory, 1947–48",None,"City of San Diego (digital copy)","1947","Part 4, PDF image 144; the namesake's line is postwar; address not transcribed",C),
      ("vienna","https://geschichte.univie.ac.at/en/node/46023","Lily Salz",None,"University of Vienna",None,"Biographical account of study and Wisconsin degrees; no OSS appointment",B),
      ("uw43","https://asset.library.wisc.edu/1711.dl/6LB5IHLXSG6EQ83/E/file-cd1d9.pdf?dl=#page=33","Minutes of the regular meeting of the Board of Regents","University of Wisconsin Board of Regents","University of Wisconsin Libraries","1943","PDF image 33, appointments item 105, French and Italian assistantship",A),
      ("uw44","https://asset.library.wisc.edu/1711.dl/MOFU2NO6M777I85/E/file-3b668.pdf?dl=#page=43","Minutes of the regular meeting of the Board of Regents","University of Wisconsin Board of Regents","University of Wisconsin Libraries","1944","PDF image 43, item 8; part-time French instructor",A),
    ):
        docs.append(source(P+ref,url,title,creator,publisher,date,locator,quality))
    return docs


def roles(r):
    roles=[]
    accepted={5:("code174","Electrician"),17:("code171","General office clerk"),20:("code174","Chauffeur or driver occupational category")}
    if r in accepted:
        ref,role=accepted[r]
        intake=historical_entry_date(CARDS[r][1])
        reserve=r==5
        basis=EARLY if r in {17,20} else OPEN
        roles.append(result(None,None,role,"unknown","medium",A,"Civilian occupation category on dated Army card",basis,
            f"The matching Army card dated {intake} records the civilian occupational category: {role}.",
            "The card does not name a workplace or establish the last civilian employer.",("army",ref)))
        roles.append(result("army","Enlisted Reserve Corps" if reserve else "U.S. Army",
            "Enlisted Reserve Corps entry" if reserve else "Army intake record; first posting unknown","military_assignment","high",A,
            "Dated Army card, not an OSS accession date",basis,
            f"The agreeing Army card records {'reserve entry' if reserve else 'Army intake'} on {intake}.",
            "Reserve entry does not establish activation or OSS transfer." if reserve else
            "This is the date on the Army card, not the date of a specific posting or OSS detail.",
            ("army","tech"),start=intake))
    elif r==10:
        for org,name,role,kind,quality,start,end,location,support,context,timing in (
          ("mgh-org","Monumenta Germaniae Historica","Staff editor, Constitutiones section","employment",B,"1907","1914",("Berlin",None,"Germany"),("mgh",),(),
           "The staff appointment ended in 1914; continued contribution through 1926 is not a longer staff appointment."),
          ("colonial","Hamburgisches Kolonialinstitut","Professor of East European history and culture","employment",B,"1914","1919",("Hamburg",None,"Germany"),("mgh",),(),
           "The institutional biography distinguishes the predecessor institute from the University of Hamburg after 1919."),
          ("hamburg","Universität Hamburg","Professor of East European history and culture; institute director","employment",B,"1919","1934",("Hamburg",None,"Germany"),("mgh","schmidt"),(),
           "The chair was curtailed in 1933. The two sources place forced retirement in June and July 1934 respectively; only the year is asserted."),
          ("state-archive","Staatsarchiv Hamburg","Researcher and editor of the Avignon records","professional_affiliation",C,"1934","1937",("Hamburg",None,"Germany"),("schmidt",),("mgh",),
           "The archive-based history documents editing work there, not a salaried archival appointment."),
          ("warburg","Warburg Institute","Teaching appointment","professional_affiliation",B,"1936",None,("London",None,"United Kingdom"),("mgh",),("warburg-ref",),
           "The institutional biography documents the teaching appointment but does not establish pay or a contract term; correspondence does not date tenure."),
          ("bryn","Bryn Mawr College","History lecturer","employment",B,"1937","1939",("Bryn Mawr","Pennsylvania","United States"),("gilbert",),("mgh",),
           "Appointed in the 1937/38 and 1938/39 academic years, concurrently teaching at Swarthmore. Earlier documented role, not immediate."),
          ("swarthmore","Swarthmore College","History teaching","employment",B,"1937","1939",("Swarthmore","Pennsylvania","United States"),("gilbert",),("mgh",),
           "Gilbert documents teaching at Swarthmore in 1937/38 and 1938/39, without a separate title. Earlier documented role, not immediate."),
        ):
            roles.append(result(org,name,role,kind,"high",quality,"Year or academic year",EARLY,
                f"The cited chronology identifies Salomon's role at {name}: {role}.",timing,support,context,start,end,location))
    elif r==16:
        roles.append(result("michigan","University of Michigan","Student; graduated in 1934","student","high",C,
            "Graduation year; enrollment start not established",EARLY,
            "The obituary dates his University of Michigan graduation to 1934, before wartime OSS service.",
            "Graduation does not establish employment; later law school and practice are separate.",("saltzstein-obit",),
            end="1934",location=("Ann Arbor","Michigan","United States")))
    elif r==24:
        for role,ref,year,precision in (
            ("French and Italian graduate assistant","uw43","1943","Summer appointment in 1943"),
            ("Part-time instructor in French","uw44","1944","Second semester of academic year 1943–44"),
        ):
            roles.append(result("wisconsin","University of Wisconsin",role,"employment","medium",A,precision,OPEN,
                f"The regents' minutes list a Lily Salz as {role.lower()} in {year}.",
                "The role is documented for the instructor; neither her identity with this filing nor the sequence against OSS is established.",
                (ref,),("vienna",),start=year,end=year,location=("Madison","Wisconsin","United States")))
    return roles


def build(db, archive, started, completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    orgs=[existing_org(db,P+k,oid) for k,oid in (
      ("army",ARMY_ID),("hamburg","b1b3738f-f343-5364-8679-c9cb4c2349ba"),
      ("warburg","564db584-4296-59f9-b5ae-884fdbf3f54f"),("michigan","4ee8a858-3cd1-5a2d-94a7-0d3c7a3fdb3a"),
      ("bryn","10b52f93-0a51-5b19-ae11-fe45a4ba891d"),("swarthmore","fb0648df-23c8-5fd9-bd9e-4491ce8ecf13"),
      ("wisconsin","4a1a13c4-1aee-5ab1-ac44-16b7a037b7d4"))]
    for ref,name,kind,city,notes in (
      ("mgh-org","Monumenta Germaniae Historica","historical research institute","Berlin","Historical editorial staff, not its modern headquarters."),
      ("colonial","Hamburgisches Kolonialinstitut","higher education institution","Hamburg","Historical institution, kept distinct from the subsequent University of Hamburg."),
      ("state-archive","Staatsarchiv Hamburg","state archive","Hamburg","Institutional research affiliation is not proof of paid employment."),
    ):
        orgs.append(dict(key=P+ref,canonical_name=name,historical_name=name,organization_type=kind,
            sector="academia_and_research",city=city,country="Germany",normalization_notes=notes))
    cases={}
    for r,(name,_,identity,status,refs,match,follow) in ROWS.items():
        prior=DOC if r==10 else ID if r in CONFLICT_ROWS else ARCHIVE
        cases[r]=(name,BOX,prior,19 if r==4 else 5,identity,status,None,match,f"Box 673: {follow}",("army",*refs),roles(r))
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE,access_date=DATE)
    for attempt, (r, row) in zip(b["research_attempts"],ROWS.items(),strict=True):
        attempt.update(query_variant_type="box673_documentary_review",
            query_text=f"{row[0]}: Box 673 printed row; Army field as available and bounded literal search; "+", ".join(row[4]),
            candidate_sources_rejected=int(r in CONFLICT_ROWS or r in (4,9,13,14,15,30)),
            rejection_reasons=row[5])
        if r in CONFLICT_ROWS | {24}:
            b["claims"].append(dict(key=P+f"identity-{r}",person_id=attempt["person_id"],claim_type="identity",
                claim_text=row[5],evidence_paraphrase=row[5],identity_match_assessment=row[5],match_notes=row[5],
                temporal_assessment="The record comparison does not establish an OSS accession or a departure from civilian work.",
                source_quality=A,claim_confidence="medium" if r==24 else "conflicting",
                publication_status="publish_qualified" if r==24 else "conflicting",
                sources=[dict(source_key=P+v) for v in ("index",*(row[4] if r==24 else ("army",)))]))
    for u, r in zip(b["person_updates"],ROWS,strict=True):
        if r in CONFLICT_ROWS:
            u["archival_review_priority"]="critical"
    revise(db,b,"joseph-salvage-army-b834","joseph-salvage-army-claim-b834","army",SALVAGE,
        "The federalization roster lists Salvage in Service Battery, 258th Field Artillery, and separately prints dates for federal service.",
        "The roster's January 1941 federal-service date and the February 1941 Army card are separate entries. Neither establishes continuous tenure in this unit or whether it immediately preceded OSS.",
        ("nymuseum",),("army",),prefix=P,start_date=None,end_date=None,
        date_precision="Roster's federal-service span: 1941-01-23 to 1946-01-07; unit tenure not dated")
    return b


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
