"""Reconcile Box 671, including documented work that overlapped OSS service."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import ROOT, source, organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import A, B, EARLY, ENTRY, OPEN
from scripts.generate_batch1399_box663_closeout import revise

DATE,BOX,P="2026-12-05",671,"b1407-box671-"
OUT=ROOT/f"research/evidence-box671-closeout_batch-1407_{DATE}.json"
REVIEWER="Before OSS: Box 671 archival chronology, architecture, economics, and Army comparisons"
F,H,U,X,PR="confirmed","high_confidence","unresolved","conflicting","probable"
ID,CONFLICT,EMP,DOC="needs_identity_review","conflicting_sources","verified_employer_found","documented_prewar_employer_found"
EERO,SACHS,SABATHE,STANLEY,SAUL,SAENZ=(405,43),(406,8),(405,45),(406,3),(406,12),(406,18)
EERO_ID=("The distinctive approximate name in print, together with the CIA's institutional biography and Yale and Cranbrook collections, "
         "supports the architect Eero Saarinen. The original Egro Saarinew transcription remains on the archival filing.")
SACHS_ID=("The unusual full name, economist's career and explicit OSS consulting role agree between the Roosevelt Library papers "
          "and the 1945 contemporary profile. The finding aid dates his formal appointment, not necessarily his first informal contact.")
STANLEY_ID=("The full Army field agrees, but the Army surname is printed Sabolefski rather than Sabolepski. Distinctive given name, "
            "middle initial and a one-letter difference support a variant without rewriting the index. The card offers no usable occupational detail.")
ROWS={
 (405,42):("William F Saale","T SGT",ARCHIVE,U,ARCHIVE,None,(),
     "The full printed field and the literal initialized-name probe miss. No other wartime record supplies a unique workplace or order.",
     "Obtain the original field and signature; verify date, first unit, and prior civilian occupation."),
 EERO:("Egro Saarinew","",EMP,H,EMP,["Eero Saarinen"],("yale","moma","cia","cranbrook","helsinki","theatre"),EERO_ID,
     "Request the original appointment and design-firm records to distinguish OSS entry and release dates, separate projects and the partnership name."),
 (405,44):("Manuel Sabat","",ARCHIVE,U,ARCHIVE,None,(),
     "The literal Army name probe finds no candidate. Similar French and Iberian surnames lack a dated OSS link.",
     "Find the signed original, place of service, and earlier employer before adopting spelling variants."),
 SABATHE:("Jacques Sabathe","PVT",ARCHIVE,F,TEMPORAL,None,("code172",),
     "The exact field and distinctive name identify the July 1942 Army card. The code combines stewards, housekeepers and hostesses.",
     "Identify the named prior employer and exact role; check the first unit and OSS transfer, not a namesake's French or hospitality record."),
 (405,46):("Gerald V Sabatino","CAPT",ARCHIVE,U,ARCHIVE,None,(),
     "No literal initialized-name Army hit or officer record bridges the captain's filing. Contemporary Sabatino material names unrelated soldiers.",
     "Find his dated commission and an independent identifier and signed employment history."),
 (406,1):("Harriet W Sabine","CAF-5",ARCHIVE,U,ARCHIVE,None,(),
     "No literal Army candidate or independent signed work history matches the CAF-5 filing.",
     "Retrieve the original civilian application, full middle name and earlier employer."),
 (406,2):("Knute Sabo","PFC",ARCHIVE,U,ARCHIVE,None,(),
     "No literal Army namesake or independent geographic and unit match was identified. Do not infer nationality or a prior trade from the name.",
     "Check signed name variants and the original military and civilian records."),
 STANLEY:("Stanley J Sabolepski","CPL",ARCHIVE,H,TEMPORAL,["Stanley J Sabolefski"],(),STANLEY_ID,
     "Compare the original signed surname and matching field; identify his first unit and an employer from other evidence."),
 (406,4):("Otto A Saborsky","1ST LT",ARCHIVE,PR,ID,None,("saborsky",),
     "One literal Army intake has no protected field for comparison. Its 1919 birth cohort agrees with the VA record for a later lieutenant colonel, not an OSS commission or a prewar employer.",
     "Find a dated first-lieutenant commission or OSS posting before applying the unbridged 1941 card; exclude later insurance work."),
 (406,5):("Marco P Sabovich","SP x 3C",ARCHIVE,U,ID,None,(),
     "The seven-digit Army comparison and literal name probe miss. Neither checks the original naval appointment; preserve SP x 3C exactly.",
     "Find naval muster and signed records for this grade, then verify an earlier workplace."),
 (406,6):("Sarah C Sabow","",ARCHIVE,U,ARCHIVE,None,(),
     "No literal Army hit or contemporary source independently links the ungraded filing to an earlier role.",
     "Inspect the signed name and civilian employer statement; test alternate spellings only as leads."),
 (406,7):("William L Sachbe","SGT",ARCHIVE,U,ARCHIVE,None,(),
     "No literal Army hit or independently linked earlier role. A similar spelling is not evidence enough to substitute a different biography.",
     "Check the original signature and military field; require a dated work source."),
 SACHS:("Alexander Sachs","",DOC,H,EMP,None,("fdr","fdrwar","fdrclients","ny","nra","cowles","lehman-history"),SACHS_ID,
     "Request the March 22, 1944 appointment and compare contracts, pro bono roles and paid clients before labeling any organization his immediate employer."),
 (406,9):("Bernard Sachs","PFC",CONFLICT,X,CONFLICT,None,(),
     "The full printed field identifies a different Army name. Six literal Army candidates and the physician namesake are not matching evidence.",
     "Inspect original field and signed name and require corroboration before a new match."),
 (406,10):("James B Sackrider","SGT",ARCHIVE,U,ID,None,(),
     "The printed field misses. A single literal card differs by one digit; no signed unit or work record gives an independent bridge.",
     "Check the original field, name and birth cohort before accepting the near match or workplace."),
 (406,11):("Sara R Sacks","",ARCHIVE,U,ARCHIVE,None,(),
     "Literal Army search misses and no corroborated earlier work for the ungraded filer was found.",
     "Find the full middle name and a signed personnel application before applying civilian namesakes' roles."),
 SAUL:("Saul Sacks","T-3",ARCHIVE,F,TEMPORAL,None,(),
     "The full field and name agree, but the surviving Army entry is dated October 1946. That date and its civilian code cannot establish pre-OSS work.",
     "Locate the earlier WWII appointment and civilian record; distinguish wartime intake from the later Army record."),
 (406,13):("Henry R Sacrett","",ARCHIVE,U,ARCHIVE,None,(),
     "No literal Army result or independent pre-OSS appointment was located for the printed spelling.",
     "Inspect the original signature and verify an earlier employer and any alternate spelling."),
 (406,14):("Sushi M Sadi","MAJ",ARCHIVE,U,ARCHIVE,None,(),
     "The bounded literal Army probe and inspected name leads do not identify the major. No nationality, occupation or transcription correction follows from the rank.",
     "Request the signed original and an independently dated roster that can substantiate a transliteration."),
 (406,15):("Mumir M Sadim","WAE",ARCHIVE,U,ARCHIVE,None,(),
     "The exact printed name returns no literal Army lead. No dated institution was linked to this WAE filing.",
     "Find the signed appointment and clarify the printed name/grade from records; do not infer a job or nationality."),
 (406,16):("Ralph B Sadler","CAF-5",ARCHIVE,U,ARCHIVE,None,(),
     "No literal Army result or earlier named civilian employer was independently tied to this CAF-5 filer.",
     "Find signed civilian appointment and prior work; use independent time and geography rather than rank or name alone."),
 (406,17):("Leo S Sadowski","PFC",ARCHIVE,U,ARCHIVE,None,(),
     "Both the full printed field and initialized-name search miss; other Sadowski biographies lack the same field and a second corroborator.",
     "Check the original field and signed spelling, then date a candidate's unit and civilian job."),
 SAENZ:("Preston Saenz","S SGT",ARCHIVE,F,TEMPORAL,None,("code171","hqd"),
     "The exact field and name identify November 1942 Army entry. The NARA finding aid names Saenz as a roll boundary, not a dated prior posting.",
     "Retrieve the Headquarters Detachment record card and earlier orders. Identify the unnamed office associated with the civilian category."),
 (406,19):("Eugene H Saerchinger","2ND LT",ARCHIVE,PR,ID,None,("hqd",),
     "The initialized name appears at the start of a NARA Headquarters Detachment roll. The listing does not resolve the indexed second-lieutenant grade, earlier unit or pre-OSS work.",
     "Inspect the named Roll 13 card and officer appointment; do not infer a promotion or previous employer from the boundary."),
}

CARDS={
 SABATHE:("name_agrees","150742","225",ENTRY,"02","L2"),
 STANLEY:("name_conflict","160242","999",ENTRY,"19","22"),
 (406,9):("name_conflict","190343","475",ENTRY,"19","N1"),
 SAUL:("name_agrees","221046","052",ENTRY,"19","23"),
 SAENZ:("name_agrees","051142","137",ENTRY,"22","85"),
}
MISSES={(405,42),(406,5),(406,10),(406,17)}
LITERALS={"405/45":1,"406/4":1,"406/9":6,"406/10":1,"406/12":1,"406/18":1}


def verify(db, archive):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),archive_location
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(*key,*v[:2],"","230/86/39/07") for key,v in ROWS.items()]
    indexed,reviews=plan(db,405,406,True)
    selected={k:v for k,v in reviews.items() if (v["page"],v["row"]) in ROWS}
    assert {(v["page"],v["row"]) for v in selected.values()}==set(CARDS)|MISSES
    assert {(v["page"],v["row"]) for v in selected.values() if v["comparison_basis"]!="exact_eight_digit"}=={(406,5)}
    assert not any(v["shared_identifier"] for v in selected.values())
    seen={}
    for card in _verified_scan(archive,indexed,ARMY_BULK_SHA256)[0]:
        if v:=selected.get((card.source_record_id,card.person_id)):
            key=(v["page"],v["row"])
            assert key not in seen
            seen[key]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout,card.birth_year_code,card.nativity_code)
            if key==STANLEY:
                assert tuple(_tokens(card.army_name))==("SABOLEFSKI","STANLEY","J")
    assert seen==CARDS
    probes={f"{p}/{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(last,first,mi,suffix))))),field or "",True)
            for p,r,last,first,mi,suffix,field in db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,
                suffix,serial_number_normalized FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,))}
    hits=scan_name_leads_bounded(archive,probes)
    assert {k:len(v.leads) for k,v in hits.items() if v.leads}==LITERALS
    assert not any(v.saturated for v in hits.values())
    assert hits["406/10"].leads[0].digit_differences==1


FDR="https://www.fdrlibrary.org/documents/356632/390886/findingaid_sachs.pdf/ab2a7ea0-a007-4d84-b339-a5588366a11f"


def documents():
    idx,army,tech,code=official()
    docs=[dict(index_doc(idx,P,405,42,BOX),locator="Printed p. 405, rows 42–46; Box 671"),
          dict(index_doc(idx,P,406,1,BOX),key=P+"index406",locator="Printed p. 406, rows 1–19; Box 671"),
          dict(army,key=P+"army",locator="Exact fields and one comparison-only shorter field; full fields withheld"),
          dict(tech,key=P+"tech",locator="PDF images 45–46; Army entry and civilian category")]
    for page,label in ((171,"stenographers and typists"),(172,"housekeepers, stewards and hostesses")):
        docs.append(dict(code,key=P+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",locator=f"PDF image {page}; {label}"))
    for k,url,title,creator,publisher,date,loc,q in (
      ("yale","https://ead-pdfs.library.yale.edu/4418.pdf#page=5","Guide to the Eero Saarinen Collection","Laura Tatum and others","Yale University Library","2006-09","MS 593, biographical history, printed p. 5 (also p. 44, Swedish Playhouse design work)",B),
      ("moma","https://assets.moma.org/documents/moma_catalogue_1803_300190105.pdf#page=53","Organic Design in Home Furnishings",None,"Museum of Modern Art","1941","Printed p. 48, biographical index entry for Eero Saarinen; education and design work",C),
      ("cia","https://www.cia.gov/stories/story/eero-saarinen-a-place-in-architectural-history/","Eero Saarinen: A Place in Architectural History","Central Intelligence Agency","Central Intelligence Agency","2017-12-21","Early life, And the Winner Is, and Irreplaceable; institution supplies differing OSS end year from Yale",B),
      ("cranbrook","https://archives.cranbrook.edu/repositories/2/resources/43","J. Robert F. and Pipsan Saarinen Swanson Papers","Cranbrook Archives","Cranbrook Center for Collections and Research",None,"Biographical note: 1939 partnership and 1941–42 Center Line housing work",B),
      ("helsinki","https://www.hel.fi/hel2/ksv/liitteet/2022_kaava/0740_78_Asemakaavan_muutosehdotuksen_12792_selostus.pdf#page=109","Jarl Eklund: architectural history in the Helsinki planning appendix",None,"City of Helsinki","2022","PDF image 109, printed p. 15 of the appendix; links Saarinen's work to Eklund's office",B),
      ("theatre","https://svenskateatern.fi/historia/","Historia: 1935 – Den stora ombyggnaden","Svenska Teatern","Svenska Teatern",None,"1935–36 refurbishment identifies Saarinen and Eklund as cooperating architects; the theatre is a project, not the employer",B),
      ("fdr",FDR+"#page=2","Papers of Alexander Sachs: biographical sketch",None,"Franklin D. Roosevelt Presidential Library",None,"Accessions 83-16, 85-13, 86-6; PDF image 2, education and employment chronology",B),
      ("fdrwar",FDR+"#page=3","Papers of Alexander Sachs: wartime appointments",None,"Franklin D. Roosevelt Presidential Library",None,"Same finding aid; PDF image 3, 1942 oil council and March 22, 1944 OSS consultant designation; board roles separate",B),
      ("fdrclients",FDR+"#page=4","Papers of Alexander Sachs: special studies and legal matters",None,"Franklin D. Roosevelt Presidential Library",None,"Same finding aid; PDF image 4, Cities Service study and United Gas Pipeline engagement",B),
      ("ny","https://www.newyorker.com/magazine/1945/12/01/the-contemporanious-memoranda-of-dr-sachs","The Contemporaneous Memoranda of Dr. Sachs",None,"The New Yorker","1945-12-01","Contemporary profile, early clerkship, 1942 resignation, independent consulting and unpaid Petroleum Industry War Council advice",C),
      ("nra","https://www.archives.gov/research/guide-fed-records/groups/009.html","Records of the National Recovery Administration","National Archives and Records Administration","National Archives and Records Administration",None,"RG 9; Research and Planning Division institutional context",A),
      ("cowles","https://cowles.yale.edu/sites/default/files/2022-09/m01-all.pdf#page=14","Dynamic Economics","Charles F. Roos","Cowles Commission / Yale University digital copy",None,"PDF image 14; firsthand account refers to Sachs as NRA division director",C),
      ("lehman-history","https://hollisarchives.lib.harvard.edu/catalog/bak00042","Lehman Brothers records","Baker Library","Harvard Business School",None,"Corporate records finding aid; institutional context, not evidence that Lehman Brothers directly employed Sachs",B),
      ("hqd","https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3","OSS HQ & HQ Detachment: personnel folder list","National Archives and Records Administration","National Archives and Records Administration",None,"Printed list p. 3; Preston Saenz ends Roll 12 and Eugene H. Saerchinger begins Roll 13. This is an access pointer, not an inspected card.",A),
      ("saborsky","https://www.vlm.cem.va.gov/OTTOASABORSKY/E5EEBEE","Otto A Saborsky","National Cemetery Administration","US Department of Veterans Affairs",None,"Veterans Legacy Memorial; confirms later rank and birth cohort, not the date or branch of the OSS appointment",A),
    ):
        docs.append(source(P+k,url,title,creator,publisher,date,loc,q))
    return docs


def roles(key):
    if key in {SABATHE,STANLEY,SAENZ}:
        date=historical_entry_date(CARDS[key][1])
        name="Army entry; first unit unknown"
        items=[result("army","U.S. Army",name,"military_assignment",
                      "medium" if key==STANLEY else "high",A,
                      "Army intake date; unit and OSS appointment unknown",EARLY if key==STANLEY else OPEN,
                      f"The Army card records {date} as Army entry.",
                      "The date precedes OSS, but the surname spelling differs and the appointment has not been inspected." if key==STANLEY else
                      "The card does not establish his first unit, transfer or OSS appointment.",("army","tech"),start=date)]
        if key!=STANLEY:
            ref,title=("code172","Housekeepers, stewards and hostesses category") if key==SABATHE else ("code171","Stenographer or typist category")
            items.append(result(None,None,title,"unknown","medium",A,"Civilian category recorded at Army intake",OPEN,
                f"The Army card records civilian code {CARDS[key][2]}: {title}.",
                "No named employer, work dates or exact earlier duties appear on the card.",("army",ref)))
        return items
    if key==EERO:
        return [
          result("grand","Académie de la Grande Chaumière","Sculpture student","student","high",B,
              "Academic years 1929–1930",EARLY,"Yale's finding aid and the 1941 MoMA catalogue identify his Paris sculpture studies.",
              "Attendance is not employment.",("yale","moma"),start="1929",end="1930",location=("Paris",None,"France")),
          result("yale-u","School of Architecture, Yale University","Architecture student; BFA in 1934","student","high",B,
              "Attendance 1931–1934 in the MoMA chronology",EARLY,"The MoMA catalogue dates his study at Yale, where the finding aid reports a fine arts degree in 1934.",
              "This is education, not a Yale job or the later honorary degree.",("moma","yale"),start="1931",end="1934",location=("New Haven","Connecticut","United States")),
          result("geddes","New York office of Norman Bel Geddes","Design work in architectural office","employment","high",B,
              "After Yale degree, before OSS; exact work dates not stated",EARLY,"Yale's finding aid identifies brief architectural design work at Norman Bel Geddes's office.",
              "The related World's Fair work does not make the client, exhibit or fair organization the employer; the office dates are not given.",("yale",),("cia",),field="named",location=("New York","New York","United States")),
          result("eklund","Jarl Eklund","Architectural work on the Swedish Theatre renovation","professional_affiliation","high",B,
              "Renovation 1935–1936; pay and appointment dates unknown",EARLY,"MoMA, Yale and the Swedish Theatre identify Eero Saarinen's design collaboration with Jarl Eklund in Helsinki.",
              "Helsinki sources place work at Eklund’s office. The theatre was a project; the sources do not establish a payroll contract.",("moma","theatre","helsinki"),("yale","cia"),start="1935",end="1936",location=("Helsinki",None,"Finland")),
          result("flint","Flint Institute of Research and Planning","Architectural and city planning collaborator","professional_affiliation","high",C,
              "1936–1938 in contemporary account",EARLY,"The 1941 MoMA biographical index records work on housing and city planning with the Flint Institute of Research and Planning.",
              "Participation establishes an institutional affiliation, not necessarily a full-time salaried post.",("moma",),start="1936",end="1938",location=("Flint","Michigan","United States")),
        ]
    if key==SACHS:
        items=[]
        for org,found,role,kind,start,end,q,refs,context,note in (
          ("townsend","Townsend Harris High School","Secondary student","student","1908","1910",B,("fdr",),(),"Separate school listed alongside the College of the City of New York."),
          ("ccny","College of the City of New York","Student","student","1908","1910",B,("fdr",),(),"The finding aid identifies attendance, not a degree or employment."),
          ("columbia","Columbia College","Student; B.S. in 1912","student","1910","1912",B,("fdr",),("ny",),"Not an employer or a later teaching appointment."),
          ("harvard","Harvard College","Graduate student and fellowship recipient","student","1915","1917",B,("fdr",),(),"The finding aid lists two fellowships; it does not establish a payroll appointment."),
          ("lee","Lee Higginson & Co.","Statistician, municipal-bond department","employment","1913","1914",B,("fdr","ny"),(),"Named investment-banking employer; the contemporary profile describes an early clerical role."),
          ("meyer","Walter Eugene Meyer","Economist and investment analyst","employment","1922","1929",B,("fdr",),(),"The finding aid names Meyer, not a particular firm; do not substitute a later government or newspaper position."),
          ("nra","National Recovery Administration, Division of Research and Planning","Organizer and first director","government_assignment","1933-06","1933-09",B,("fdr","cowles"),("nra",),"Presidential Library lists voluntary service; title and timing are documented, salary is not."),
          ("compact","Interstate Oil Compact Commission","Chair, Advisory Committee on Economics","volunteer","1938","1945",B,("fdrwar",),(),"The committee role spans OSS service and is distinct from paid employment and other commission roles."),
          ("petroleum","Petroleum Industry War Council","Economic adviser, unpaid","volunteer","1942",None,B,("fdrwar","ny"),(),"This advisory role predated the dated formal OSS appointment; an industry council is not an oil company employer."),
          ("cities","Cities Service Oil Co.","Independent economic study for the company","professional_affiliation","1942","1945",B,("fdrclients",),("fdrwar",),"A named client project that overlaps OSS; no employment or paid retainer is established."),
          ("united","United Gas Pipeline Co.","Special collaborator on a regulatory matter","professional_affiliation","1941","1943",B,("fdrclients",),("fdrwar",),"The finding aid documents a specific engagement, not a payroll position."),
        ):
            precision=(f"{start}–{end}; spans documented OSS service" if org in {"compact","cities"}
                       else f"{start}–{end}; exact dates not stated" if end else f"Documented in {start}; end date not stated")
            items.append(result(org,found,role,kind,"high",q,precision,EARLY,
                f"The archival chronology documents Sachs as {role.lower()} at or for {found}.",
                note,refs,context,start=start,end=end,field="named" if kind=="employment" else None))
        return items
    return []


def identity(key,person,slot,description,refs,grade,status,quality):
    return dict(key=key,person_id=person,claim_type="identity",claim_text=description,evidence_paraphrase=description,
                identity_match_assessment=description,match_notes=ROWS[slot][8],
                temporal_assessment="This assessment does not imply an undocumented employment or OSS accession date.",
                source_quality=quality,claim_confidence=grade,publication_status=status,
                sources=[dict(source_key=P+("index" if slot[0]==405 else "index406"),
                              locator_override=f"Printed p. {slot[0]}, row {slot[1]}")]+[dict(source_key=P+r) for r in refs])


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    original={
        "firm":("eero-saarinen-firm-b831","eero-saarinen-immediate-firm-b831"),
        "cranbrook-academy":("eero-saarinen-cranbrook-b831","eero-saarinen-cranbrook-earlier-b831"),
        "independent":("alexander-sachs-independent-b832","alexander-sachs-independent-immediate-b832"),
        "lehman":("alexander-sachs-lehman-corporation-b832","alexander-sachs-lehman-b832"),
    }
    known={"army":ARMY_ID,"ccny":"712fb18c-4920-5bec-ba7f-c4736c829bb7","harvard":"45ddf347-21c6-59f5-a8ae-517418adf941",
           "yale-u":"373e2a1d-2ff1-53fa-98d9-128886465dd0"}
    for k,(akey,_) in original.items():
        known[k],=db.execute("SELECT organization_id FROM affiliations WHERE affiliation_id=?",(_stable_id("affiliation",akey),)).fetchone()
    orgs=[existing_org(db,P+k,oid) for k,oid in known.items()]
    for k,n,sector,kind,city,region,country,note in (
       ("grand","Académie de la Grande Chaumière","academia_and_research","art school","Paris",None,"France","Historical art school; preserve the original accent."),
       ("geddes","Office of Norman Bel Geddes","engineering_science_and_technology","architectural design office","New York","New York","United States","The Yale finding aid's named office, not the 1939 fair or a corporate design client."),
       ("eklund","Office of Jarl Eklund","engineering_science_and_technology","architectural office","Helsinki",None,"Finland","Collaboration documented at the office; no payroll is presumed."),
       ("flint","Flint Institute of Research and Planning","engineering_science_and_technology","planning institute","Flint","Michigan","United States","Name from the contemporary MoMA biographical index."),
       ("townsend","Townsend Harris High School","academia_and_research","school","New York","New York","United States","Historical school as named by the Roosevelt Library; no successor assumed."),
       ("columbia","Columbia College","academia_and_research","college","New York","New York","United States","Named college rather than the broader university."),
       ("lee","Lee Higginson & Co.","finance_and_banking","investment bank",None,None,"United States","Historical name as recorded in Sachs's papers."),
       ("meyer","Walter Eugene Meyer (private investment work)","finance_and_banking","individual employer",None,None,"United States","The finding aid names the individual employer but not a separate firm."),
       ("nra","National Recovery Administration, Division of Research and Planning","federal_government","federal division",None,None,"United States","Historical division, separate from the National Industrial Recovery Board."),
       ("compact","Interstate Oil Compact Commission","state_or_local_government","interstate commission",None,None,"United States","Historical commission, not a petroleum producer or commercial employer."),
       ("petroleum","Petroleum Industry War Council","business_and_industry","industry advisory council",None,None,"United States","Wartime coordinating council, not an oil company or a confirmed employer."),
       ("cities","Cities Service Oil Company","business_and_industry","oil company",None,None,"United States","Named client for a study, not a proven employer; no modern successor substituted."),
       ("united","United Gas Pipeline Company","business_and_industry","gas pipeline company",None,None,"United States","The finding aid calls it United Gas Pipeline Co.; collaboration, not documented employment."),
    ):
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,sector=sector,organization_type=kind,city=city,state_or_region=region,
                         country=country,normalization_notes=note))
    docs=documents()
    out=None
    ids={}
    for page in (405,406):
        cases={r:(name,BOX,old,3,who,status,variants,match,f"Box {BOX}: {follow}",("army",*refs),roles((page,r)))
               for (pg,r),(name,_,old,who,status,variants,refs,match,follow) in ROWS.items() if pg==page}
        fragment=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=page,access_date=DATE)
        for a in fragment["research_attempts"]:
            r=int(a["key"].rsplit("-",1)[1]); k=(page,r)
            ids[k]=a["person_id"]
            a.update(query_variant_type="box671_documentary_review",
                query_text=f"{ROWS[k][0]}: Box 671 printed name, bounded Army comparison, and selected archival sources; "+"; ".join(ROWS[k][6]),
                candidate_sources_rejected=int(k in {(405,44),(405,46),(406,4),(406,5),(406,9),(406,10),SAUL,(406,19)}),
                rejection_reasons=ROWS[k][7])
        if out is None:
            out=fragment
        else:
            for k in ("affiliations","claims","person_updates","research_attempts"):
                out[k].extend(fragment[k])
    revise(db,out,*original["firm"],"firm",EERO_ID,
        "Cranbrook dates the partnership to 1939; the archival and CIA biographies document earlier civilian practice and its continuation during government work.",
        "The sources do not establish departure from the partnership in 1942. Yale dates OSS work to 1942–45, while the CIA narrative says it continued until 1944; an exact OSS release date is not asserted.",
        ("yale","cia","cranbrook"),prefix=P,end_date=None,last_civilian_pre_service=False,
        date_precision="Partnership documented from 1939; continued into OSS years; departure date not supplied")
    dup=dict(out["claims"][-1],key="eero-saarinen-last-civilian-b831",claim_type="other_pre_oss_affiliation",
        claim_text="The design partnership was civilian practice that overlapped OSS work, not a documented last job before separate military service.",
        evidence_paraphrase="Yale and Cranbrook describe the partnership as a continuing architecture practice, while the CIA identifies distinct OSS design duties.")
    out["claims"].append(dup)
    revise(db,out,*original["cranbrook-academy"],"cranbrook-academy",EERO_ID,
        "The Yale and CIA biographies place Saarinen's Cranbrook teaching and design activity after European travel.",
        "The reported teaching and design are not evidence of a particular salary, hiring contract or exact academic appointment dates.",
        ("yale","cia"),prefix=P,start_date=None,date_precision="After European study and work; exact teaching dates not established")
    revise(db,out,*original["independent"],"independent",SACHS_ID,
        "Sachs began independent economic consulting in 1942, before the March 22, 1944 special consultant designation recorded by the Roosevelt Library.",
        "Independent practice continued alongside the OSS role. No client is treated as his employer, and no intervening military assignment is established.",
        ("fdr","fdrwar","ny"),prefix=P,claim_confidence="high",source_quality=B,publication_status="published",
        pre_oss_temporal_basis="strongly_date_bounded",last_civilian_pre_service=False,
        date_precision="Independent consulting begins in 1942; OSS designation dated March 22, 1944")
    revise(db,out,*original["lehman"],"lehman",SACHS_ID,
        "Sachs directed economics and investment research at Lehman Corporation from 1929 and was its vice president from 1936 until leaving executive work in 1942.",
        "He remained a director separately. Lehman Corporation was an investment company established by Lehman Brothers, not interchangeable with it.",
        ("fdr","ny"),("lehman-history",),prefix=P,start_date="1929",role_title="Director of Economics and Investment Research; later vice president",
        date_precision="Research director 1929–1942; vice president 1936–1942; board membership was separate")
    for key,slot,refs,grade,status,q in (
      ("identity-stanley-j-sabolepski-b832",STANLEY,("army",),"high","published",A),
      ("identity-saul-sacks-b832",SAUL,("army",),"confirmed","published",A),
      ("conflict-bernard-sachs-b832",(406,9),("army",),"conflicting","conflicting",A),
      (P+"unaccepted-sackrider",(406,10),("army",),"low","withheld_low_confidence",A),
      (P+"unaccepted-saborsky",(406,4),("army","saborsky"),"low","withheld_low_confidence",A),
    ):
        out["claims"].append(identity(key,ids[slot],slot,ROWS[slot][7],refs,grade,status,q))
    out["claims"].append(dict(key=P+"eero-date-conflict",person_id=ids[EERO],claim_type="other_pre_oss_affiliation",
         claim_text="Sources differ on when Eero Saarinen’s OSS work ended.",evidence_paraphrase="The Yale finding aid says 1945; the CIA biography says 1944.",
         match_notes="Both institutional biographies identify the same architect and designer.",
         identity_match_assessment=EERO_ID,temporal_assessment="Neither biographical account supplies an exact release order. The discrepancy does not establish the end of civilian practice.",
         source_quality=B,claim_confidence="conflicting",publication_status="conflicting",
         sources=[dict(source_key=P+k) for k in ("yale","cia")]))
    for u in out["person_updates"]:
        if u["person_id"]==ids[(406,9)]:
            u["archival_review_priority"]="critical"
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",required=True,type=Path)
    parser.add_argument("--army-zip",required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
