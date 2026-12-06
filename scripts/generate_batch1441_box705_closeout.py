"""Produce evidence and individual follow-ups for the twenty Box 705 filings."""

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
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, POSS, U, VER, load_old
from scripts.generate_batch1435_box699_closeout import PRE

BOX, DATE = 705, "2026-12-06"
P = "b1441-box705-"
OUT = ROOT / f"research/evidence-box705-closeout_batch-1441_{DATE}.json"
CONF = "confirmed"
CONFLICT = "conflicting_sources"
SHIB = ("The exact distinctive name links the index, the University of California memorial, the wartime Berkeley study papers "
        "and the institutional Military Intelligence Service roster. The dated papers establish civilian research duties; the "
        "military roster records training, not an effective OSS appointment.")
SHILS = ("The initialized name in the index agrees with the identifiable Chicago sociologist documented by the university, "
         "his autobiographical account and the CV described by Vanderstraeten. Chicago identifies British Army and OSS work, "
         "but the effective agency, capacity and dates of the first wartime appointment remain uncertain.")
SHILZONY = ("The February 1942 trade notice describes Frederick Shilzony in two distinct radio and motion-picture contexts. "
            "The historical callbook supplies the exact middle initial and the radio context. No independent OSS personnel document "
            "connects the industry candidate to this filing, so the match remains probable.")
SHIMONDLE = ("An exact protected-field comparison agrees on the name elements except for the middle element. Neither "
             "the difference nor the Reserve-to-OSS chronology can be resolved without the original records.")
JACK = ("The protected field selects an Army Reserve entry with a substantively different name. "
        "The Reserve date and civilian grouping cannot be assigned to the indexed private.")
HALDOR = ("The exact protected field and initialized name agree on the Army record, and the official award list independently "
          "identifies the indexed staff sergeant. The intake grouping is not his military duty or evidence of a named civilian employer.")
EZRA = ("The official award record directly identifies the indexed major; the shortened Army lead misses and the literal "
        "Army name is unlinked. A professional finding aid does not establish his association with its firm before wartime service.")

ROWS = {
    (424,32):("Edward Shevick",U,ARCHIVE,ID,"One Army literal lead and the uncommon unnumbered name do not establish the same person.",
              "Find the original signed application and another wartime identifier.",()),
    (424,33):("Newson H Shewitz",U,ARCHIVE,ID,"The eligible exact comparison missed; later arts references give no wartime identity or dated earlier employer.",
              "Verify the protected field in the file and look for a contemporary work or education record.",()),
    (424,34):("Tamotsu Shibutani",H,VER,VER,SHIB,"Request Army induction and any original OSS assignment papers. Verify the project's payroll sponsor and last paid date.",("uc-mem","military","thomas","jers-aug","jers-sep","densho")),
    (424,35):("Daniel C Shields",U,ARCHIVE,ARCHIVE,"No exact eligible field or corroborated earlier workplace was found.",
              "Compare the signed middle name and career history with any military or employer record.",()),
    (424,36):("Gerard V Shields",H,ARCHIVE,OCC,"An exact name and field date Army intake to January 1941, before the intelligence agencies. The salespersons grouping names no business.",
              "Identify the business and first unit before assigning a subsequent transfer.",()),
    (424,37):("Haldor G Shields",CONF,ARCHIVE,TEMPORAL,HALDOR,"Check the earlier office, actual Army unit and original transfer orders.",("haldor-award",)),
    (424,38):("John F Shields",H,ARCHIVE,TEMPORAL,"An exact protected field selects one of twelve literal Army leads. The card dates intake and gives a civilian welding grouping.",
              "Establish the actual workplace and assignment; do not transfer John J Shields's civil-engineering entry.",()),
    (424,39):("John J Shields",H,ARCHIVE,TEMPORAL,"An exact protected field selects one of seventeen literal Army leads. The civilian civil-engineering grouping does not establish a license, firm or posting.",
              "Find the previous employer or public agency and sequence the posting; keep John F Shields separate.",()),
    (424,40):("Justine L Shields",U,ARCHIVE,ARCHIVE,"The initialized filing does not establish a match to an earlier employer or signed career history.",
              "Check the full signed middle name and appointment or work record.",()),
    (424,41):("William H Shields",U,ARCHIVE,ID,"Eight literal Army leads lack independently matching identifiers for the printed filing.",
              "Compare signed name, actual dates and first unit before attaching a civilian career.",()),
    (424,42):("Nathan Shiffman",H,ARCHIVE,TEMPORAL,"The exact Army record dates intake in December 1942 and records a general office-clerks grouping. The printed T/3 DEM does not name the office or the transfer.",
              "Read the signed work statement and orders and confirm the meaning and timing of the printed grade note.",()),
    (424,43):("Harold S Shiles",H,ARCHIVE,TEMPORAL,"The exact name and protected field identify the Army intake and broad chauffeur and driver grouping, not a carrier.",
              "Find the named employer and the first assignment and OSS orders.",()),
    (424,44):("Edward A Shils",H,VER,VER,SHILS,"Find the two social-work employers, the Chicago leave notice, and the initial national-service and OSS appointment orders.",("uchicago","cv","grosby","coi")),
    (424,45):("Frederick N Shilzony",POSS,PRE,PRE,SHILZONY,"Verify the signed OSS connection and the actual RCA and Fox terms. A film assignment need not end his RCA work.",("broadcasting","afi","radio")),
    (424,46):("William L Shimko",H,ARCHIVE,TEMPORAL,"The exact Army match dates June 1943 intake and supplies a roofers and slaters classification, not a contractor or armed-forces duty.",
              "Identify the employer if recorded and verify any intervening assignment.",()),
    (425,1):("Naotada Shimomura",U,ARCHIVE,ARCHIVE,"The unusual unnumbered name has no independently matched earlier employment or original-language spelling.",
             "Review the signed name and biographical statement. Do not adopt an unsupported spelling or Japanese-language role.",()),
    (425,2):("Walter W Shimon",U,ARCHIVE,ID,"The padded comparison yielded no card. The shortened printed field does not prove name, prior duty or workplace.",
             "Check the original field, issuing authority and signed prior work history.",()),
    (425,3):("John L Shimondle","conflicting",CONFLICT,CONFLICT,SHIMONDLE,"Read the original middle element and signed Reserve and assignment papers.",()),
    (425,4):("Ezra Shine",CONF,ARCHIVE,ARCHIVE,EZRA,"Find wartime or earlier CPA registers, signed history and commission papers before assigning any firm.",("ezra-award","ransom")),
    (425,5):("Jack E Shine","conflicting",CONFLICT,CONFLICT,JACK,"Verify the original field and signed orders; do not replace the indexed surname with the Army card's surname.",()),
}
RANKS={(424,37):"S/SGT",(424,42):"T/3 DEM",(424,43):"CPL",(425,3):"CPL",(425,4):"MAJ",(425,5):"PVT"}
CARDS={
    (424,36):("270141","175",171,"Salespersons, not elsewhere classified"),
    (424,37):("290643","137",171,"Stenographers and typists"),
    (424,38):("070643","685",174,"Welders and flame cutters"),
    (424,39):("100243","016",170,"Engineers, civil"),
    (424,42):("031242","105",171,"Clerks, general office"),
    (424,43):("300943","736",174,"Chauffeurs and drivers, bus, taxi, truck, and tractor"),
    (424,46):("290643","731",174,"Roofers and slaters"),
}
CONFLICTS={(425,3):("middle_disagreement","061142","678",RES),(425,5):("name_conflict","121142","478",RES)}
PADDED={(425,2),(425,4)}
LITERALS={(424,32):1,(424,36):1,(424,37):1,(424,38):12,(424,39):17,(424,41):8,(424,42):1,(424,43):1,(424,46):1,(425,4):1}


def verify(db,archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(row)[:6] for row in raw]==[
        (g,r,item[0],RANKS.get((g,r),""),"","230/86/40/05") for (g,r),item in ROWS.items()]
    ids,diag=plan(db,424,425,True)
    selected={k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==CARDS.keys() | CONFLICTS.keys() | PADDED | {(424,33)}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
        ("seven_digit_zero_padded_lead" if pos in PADDED else "exact_eight_digit") for k,pos in selected.items())
    seen={}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        pos=selected.get((card.source_record_id,card.person_id))
        if pos:
            assert pos not in seen
            seen[pos]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
    assert seen=={**{pos:("name_agrees",d,c,ENTRY) for pos,(d,c,_,_) in CARDS.items()},**CONFLICTS}
    counts={}
    for i in range(0,len(raw),12):
        probes={f"{g}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for g,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        for key,hits in scan_name_leads_bounded(archive,probes).items():
            assert not hits.saturated
            if hits.leads:
                counts[tuple(map(int,key.split(":")))]=len(hits.leads)
    assert counts==LITERALS


def roles(pos):
    if pos in CARDS:
        date,_,page,label=CARDS[pos]
        day=historical_entry_date(date)
        basis=EARLY if pos==(424,36) else OPEN
        timing=("The January 1941 intake predates the Coordinator of Information and formal OSS."
                if basis==EARLY else "The intake is dated, but the individual OSS sequence is not established by this record.")
        return [
            result("army","U.S. Army","Army intake; initial posting not established","military_assignment","high",A,
                   "Dated intake event only",basis,f"The exact official Army record dates intake to {day}.",
                   timing+" The card is not a transfer or posting order.",("army","tech"),start=day),
            result(None,None,label,"unknown","medium",A,"Civilian grouping on dated Army intake card",basis,
                   f"The official codebook translates the civilian grouping as {label}.",
                   timing+" No civilian organization, job contract or military specialty is named.",("army",f"code{page}")),
        ]
    if pos==(424,44):
        return [
            result("penn","University of Pennsylvania","Undergraduate student; graduated in 1931","student","high",B,
                   "Graduation in 1931; enrollment start unspecified",EARLY,
                   "Shils recalls his undergraduate study at the University of Pennsylvania. The University of Chicago memorial dates his graduation to 1931.",
                   "The sources document an education, not work for the university.",("grosby","uchicago"),end="1931",
                   location=("Philadelphia","Pennsylvania","United States")),
            result(None,None,"Social worker in New York and then Chicago","employment","high",B,"Reported in 1931–32",EARLY,
                   "The editor of Shils's autobiographical account identifies social work first in New York and then in Chicago in 1931–32.",
                   "The cited passage does not name either organization. His employers and their appointment dates are not established.",
                   ("grosby",),start="1931",end="1932",field="unnamed"),
            result(None,"American wartime government (office not established)","Reported wartime government service during university leave",
                   "government_assignment","medium",C,"Reported university leave in 1941–44; the agency sequence is unknown",OPEN,
                   "Vanderstraeten reports that Shils's 1946 CV records service for the wartime government while on leave.",
                   "This describes an interval spanning the establishment of the formal OSS; it is not proof of a particular predecessor agency or a continuous posted duty.",
                   ("cv",),("uchicago","coi"),start="1941",end="1944"),
        ]
    return []


def supplement(pg,p,old869,old870,old024):
    idx,army,tech,code=official()
    lo,hi=(32,46) if pg==424 else (1,5)
    out=[dict(index_doc(idx,p,pg,lo,BOX),locator=f"Printed p. {pg}, rows {lo}–{hi}; location 230/86/40/05"),
         dict(army,key=p+"army",locator=f"Box 705, p. {pg}; case comparisons, with protected fields withheld")]
    if pg==425:
        out.extend((dict(next(x for x in old870["sources"] if x["key"]=="nara-oss-awards-b870"),key=p+"ezra-award",
                         locator="PDF image 145; Major Ezra Shine award entry"),
                    source(p+"ransom","https://research.hrc.utexas.edu/fasearch/findingAid.cfm?eadid=00630",
                           "Daniel Stern: An Inventory of His Papers","Harry Ransom Center","University of Texas at Austin",
                           None,"Container 18.5; Ezra Shine correspondence; no prewar firm dates established",B)))
        return out
    out.append(dict(tech,key=p+"tech",locator="PDF images 44–46; Army intake dates and civilian occupational grouping"))
    for page in (170,171,174):
        out.append(dict(code,key=p+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                        locator=f"PDF image {page}; civilian occupation grouping"))
    prior={x["key"]:x for b in (old869,old024) for x in b["sources"]}
    for k,old in (("uc-mem","uc-memorial-shibutani-b869"),("military","discover-nikkei-shibutani-b869"),
                  ("densho","densho-shibutani-b869"),("broadcasting","broadcasting-shilzony-b869"),
                  ("haldor-award","nara-haldor-shields-award-b869"),("uchicago","uchicago-chronicle-edward-shils-obituary")):
        out.append(dict(prior[old],key=p+k))
    base="https://digicoll.lib.berkeley.edu/record/"
    letters=base+"171996/files/cubanc6714_b277t01_0848_3.pdf"
    for k,url,title,author,pub,date,loc,q in (
        ("thomas",base+"171686/files/cubanc6714_b298w01_0045_1.pdf#page=22",
         "Dorothy Swaine Thomas letter to Harvey Coverley","Dorothy Swaine Thomas","The Bancroft Library, University of California, Berkeley","1942-06-01",
         "JERS records, images 21–22; document date on image 21, May graduation and fieldwork on image 22",A),
        ("jers-aug",letters+"#page=15","Tamotsu Shibutani letter concerning a research inquiry","Tamotsu Shibutani",
         "The Bancroft Library, University of California, Berkeley","1944-08-14","JERS records, image 15; dated original and signature block",A),
        ("jers-sep",letters+"#page=18","Tamotsu Shibutani research correspondence","Tamotsu Shibutani",
         "The Bancroft Library, University of California, Berkeley","1944-09-12","JERS records, image 18; dated research-assistant signature block",A),
        ("cv","https://eprints.lse.ac.uk/117143/1/final_draft_LSE.pdf#page=10",
         "Making a Career in Academia: The Case of Edward Shils and Mid-Twentieth Century Sociology","Raf Vanderstraeten",
         "The American Sociologist / LSE Research Online","2022","PDF image 10, section 2; cites 1946 CV for 1938–44 appointment and 1941–44 wartime leave",C),
        ("grosby","https://api.pageplace.de/preview/DT0400.9781351535601_A30394583/preview-9781351535601_A30394583.pdf#page=12",
         "Introduction to A Fragment of a Sociological Autobiography","Steven Grosby","Transaction Publishers",None,
         "PDF image 12; summarizes Shils's undergraduate studies and social work; Shils's account of university studies begins on image 23",B),
        ("coi","https://www.archives.gov/research/guide-fed-records/groups/226.html","Guide to Federal Records: Records of the Office of Strategic Services",
         "National Archives","National Archives",None,"RG 226 §§226.1–226.2; institutional chronology, not individual appointment date",A),
        ("afi","https://catalog.afi.com/Film/27339-MANILA-CALLING","Manila Calling","American Film Institute","AFI Catalog",None,
         "Company and release sections identify the 1942 film and studio; not independent proof of Shilzony's contract",B),
        ("radio","https://hallikainen.org/org/keh/pdf/Spring_1938_Radio_Amateur_Callbook_District_6.pdf#page=26",
         "Radio Amateur Call Book, spring 1938",None,"Radio Amateur Call Book Magazine / digitized copy","1938",
         "PDF image 26; exact initialized name in the California callbook; only technical and name context used",C),
    ):
        out.append(source(p+k,url,title,author,pub,date,loc,q))
    return out


def revise(b,pg,p,old869,old870,old024):
    sources=(old869,old870,old024)
    def add(kind,key,**edits):
        item,=(x for bundle in sources for x in bundle[kind] if x["key"]==key)
        b[kind].append(dict(item,**edits))
    def links(*support,context=(),contradicts=()):
        return ([dict(source_key=p+k) for k in support]+[dict(source_key=p+k,support_type="context_only") for k in context]
                +[dict(source_key=p+k,support_type="contradicts") for k in contradicts])
    if pg==425:
        add("claims","identity-john-shimondle-conflict-b870",identity_match_assessment=SHIMONDLE,match_notes=SHIMONDLE,
            sources=links("index",contradicts=("army",)))
        add("claims","identity-jack-shine-conflict-b870",identity_match_assessment=JACK,match_notes=JACK,
            sources=links("index",contradicts=("army",)))
        add("claims","identity-ezra-shine-b870",identity_match_assessment=EZRA,match_notes=EZRA,
            sources=links("index","ezra-award",context=("army","ransom")))
        return
    add("affiliations","shibutani-jers-b869",city=None,state_or_region=None,source_quality=A,
        date_precision="Project preparations in 1942; signed research letters through September 1944",
        research_notes="The University of California sponsored the project. The dated evidence includes fieldwork in California "
                       "and project correspondence in Chicago, not one single duty location. Exact payroll administrator and separation date remain open.")
    add("affiliations","shibutani-uc-berkeley-student-b869",end_date="1942-05",date_precision="Graduated in May 1942; attendance start unverified")
    add("claims","identity-tamotsu-shibutani-b869",identity_match_assessment=SHIB,match_notes=SHIB,
        sources=links("index","uc-mem","jers-aug","military",context=("thomas",)))
    add("claims","last-civilian-shibutani-jers-b869",source_quality=A,
        claim_text="Tamotsu Shibutani worked as a research assistant on the Japanese American Evacuation and Resettlement Study before his documented Army service.",
        evidence_paraphrase="Letters dated August 14 and September 12, 1944 identify Shibutani as a research assistant. Earlier correspondence documents the university project and his fieldwork.",
        identity_match_assessment=SHIB,match_notes=SHIB,
        temporal_assessment="Named research appears before Army service documented in 1945. Neither the date of leaving the project nor an immediate OSS predecessor is established.",
        sources=links("jers-aug","jers-sep","thomas",context=("military","densho")))
    add("claims","prewar-shibutani-uc-berkeley-b869",identity_match_assessment=SHIB,
        evidence_paraphrase="In a June 1942 letter Dorothy Swaine Thomas identifies Shibutani as her student and records his May graduation.",
        temporal_assessment="May 1942 degree date; this role is not employment. Original enrollment date unknown.",
        sources=links("thomas","uc-mem"))
    add("affiliations","edward-shils-university-chicago",pre_oss_temporal_basis=EARLY,
        date_precision="Research assistant from 1934; instructor from 1938; 1941–44 leave reported",
        research_notes="The university dates the successive appointments. The scholarly reading of his 1946 CV reports an instructorship through 1944 with wartime leave from 1941. "
                       "Do not use 1941 as a separation date or 1944 as evidence of continuous teaching.")
    add("claims","employment-edward-shils-university-chicago",identity_match_assessment=SHILS,
        claim_text="The University of Chicago was Edward Shils's last documented civilian employer before his wartime government work.",
        evidence_paraphrase="The university dates his research assistantship to 1934 and College instructorship to 1938. A study of his CV reports leave from 1941 to 1944.",
        temporal_assessment="Civilian duties precede the reported leave. Neither source supplies a direct Chicago-to-OSS transfer order.",
        match_notes=SHILS,sources=links("uchicago","cv",context=("coi",)))
    add("affiliations","shilzony-rca-b869",end_date=None,date_precision="Role documented in February 1942; start and end dates unverified",
        research_notes="Contemporary notice identifies RCA communications engineering when describing a distinct film assignment. It does not report that he left RCA.")
    add("affiliations","shilzony-fox-b869",relationship_type="professional_affiliation",
        date_precision="February 1942 engagement notice; contract and period unverified",
        research_notes="The studio engagement is a documented project affiliation for the probable match, not proof of a payroll relationship or a change of employer.")
    add("claims","identity-frederick-n-shilzony-b869",identity_match_assessment=SHILZONY,match_notes=SHILZONY,
        sources=links("index","broadcasting",context=("radio","afi")))
    add("claims","prewar-shilzony-rca-b869",identity_match_assessment=SHILZONY,
        temporal_assessment="The February 1942 notice describes the RCA position but does not date its end or any OSS recruitment.",
        sources=links("broadcasting",context=("radio",)))
    add("claims","prewar-shilzony-fox-b869",identity_match_assessment=SHILZONY,
        temporal_assessment="Contemporary notice reports the project engagement. It does not establish compensation, its length or the OSS handoff.",
        sources=links("broadcasting",context=("afi","radio")))


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old869=load_old("evidence-page424-sherry-shimko-review_batch-869_2026-10-17.json")
    old870=load_old("evidence-page425-shimomura-shoemaker-review_batch-870_2026-10-17.json")
    old024=load_old("evidence_academic-to-oss-pathways_batch-024_2026-07-29.json")
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 705 documentary review",**{k:[] for k in fields})
    for pg in (424,425):
        p=P+f"p{pg}-"
        orgs=[existing_org(db,k,oid) for k,oid in (
            (p+"army",ARMY_ID),(p+"penn","bcdeff1b-eed3-546e-9cb6-3cc58f6e1e4c"),
            ("jers-b869","c2e5acf5-95fb-53ba-91b2-5840ff81aa66"),
            ("uc-berkeley-b869","dd5d0a44-0368-5e91-a5d3-074de36840ed"),
            ("university-of-chicago","f2c878b0-ee44-573d-ab30-7e4282bc85e5"),
            ("rca-communications-b869","5dff25ac-68a2-57f5-8913-bedd7524bbdb"),
            ("twentieth-century-fox-b869","c1d4bd1d-696c-53d8-85e4-fb30e7ef58bf"))] if pg==424 else []
        variants={34:["Tom Shibutani"],44:["Edward Albert Shils"]}
        cases={r:(name,BOX,prior,1,identity,status,variants.get(r) if pg==424 else None,
                  why,f"Box {BOX}: {follow}",(*refs,"army"),roles((g,r)))
               for (g,r),(name,identity,prior,status,why,follow,refs) in ROWS.items() if g==pg}
        b=assemble(db,started,completed,supplement(pg,p,old869,old870,old024),orgs,cases,
                   prefix=p,reviewer=out["reviewer"],page=pg,access_date=DATE)
        for r,u,a in zip(cases,b["person_updates"],b["research_attempts"],strict=True):
            name,identity,_,_,why,_,refs=ROWS[(pg,r)]
            a.update(query_variant_type="box705_documentary_review",
                     query_text=f"{name}: printed filing, eligible protected comparisons, bounded Army name and dated earlier-career evidence.",
                     rejection_reasons=why,candidate_sources_rejected=int((pg,r) in CONFLICTS or identity==U and (pg,r) in LITERALS))
            if refs:
                a["query_text"]+=" Targeted archival and institutional checks: "+", ".join(refs)+"."
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(b,pg,p,old869,old870,old024)
        for f in fields:
            out[f].extend(b[f])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for name,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+name,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
