"""Verify Box 700 employment, British service and protected Army comparisons."""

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
from scripts.generate_batch1433_box697_closeout import AMB, H, ID, OCC, U, load_old
from scripts.generate_batch1435_box699_closeout import CONFLICT, DONE, PRE

BOX,DATE,P=700,"2026-12-06","b1436-box700-"
OUT=ROOT/f"research/evidence-box700-closeout_batch-1436_{DATE}.json"
D="D_correlative_or_secondary"
OIL_1934_40="https://cdn.glo.texas.gov/ncu/SCANDOCS/archives_webfiles/arcmaps/webfiles/landgrants/PDFs/2/6/9/269135.pdf"
OIL_1943="https://cdn.glo.texas.gov/ncu/SCANDOCS/archives_webfiles/arcmaps/webfiles/landgrants/PDFs/5/3/0/530676.pdf"
RAF_STUDY="https://wlv.openrepository.com/server/api/core/bitstreams/c373fe1b-e1a6-4cbd-ac05-55d004e32de7/content#page=134"
SHARRAR=("The dated Humble Legal Department letterheads list Lee M. Sharrar in 1934, 1940 and 1943. A 1937 decision identifies him "
         "as counsel for the company. The March 4, 1940 letter is on PDF image 92, not image 70. The dates do not establish an unbroken "
         "term, his last civilian job, or the start of wartime service. The Rice instructor and acting-dean evidence is earlier and separate.")
SHAW=("The rare full name agrees across the 1931 RAF Reserve notice and the later OSS board record naming a British squadron leader. "
      "Wilkinson discusses him with the early No. 501 officer candidates. Later institutional accounts place him at Farm Hall but describe "
      "its British intelligence affiliation differently. The wartime worksite and a civil aircraft entry do not establish OSS employment or transfer.")
SHAUL8=("The nonshared exact field and both given-name elements agree with the Army spelling Robert S. Shaull, one additional L. "
        "Keep the official index's Shaul and do not transfer a laboratory employer from the occupation category.")
SHAUL9=("The upper William H Shaul row's exact protected field returns a different surname, not a spelling or spacing variant. "
        "The adjacent ungraded line has its own different protected field; no date or work is inherited.")
SHAUL10=("The lower William H Shaul row's nonshared field, surname and H agree; the Army card breaks the given name as WIL IAM. "
         "This is the prior reviewed identity bridge, not a match to the upper line. The clerical category names no employer.")

# Printed position, status before import, new identity/status, findings and archival action.
ROWS={
    (421,43):("Preston C Sharpe",1,H,OCC,"The exact initialized name and nonshared Army field date December 1942 intake. The verified civilian code describes textile weaving, not a particular mill.",
        "Find the employer and first Army and OSS reporting orders. Do not turn the grouping into a military job.",()),
    (421,44):("Doris Sharrai",1,AMB,ID,"The PDF clearly prints Sharrai. The adjacent Sharrar name does not independently connect the two papers or prove a spelling correction.",
        "Compare the signatures, physical jacket cross-references and separate civilian work statements.",()),
    (421,45):("Doris A Sharrar",2,H,TEMPORAL,"The CIA biography names Doris Sharrar Bohrer in OSS, and the obituary supplies the expanded Doris Arlene Sharrar. They confirm Montgomery Blair High School in 1940. Passing a civil-service exam is not evidence of prior employment. The similarly spelled Sharrai remains separate.",
        "Obtain the signed work history for the interval between graduation and the 1942 OSS hire; compare both jackets before any merge.",
        ("doris-cia","doris-obituary","doris-interview")),
    (421,46):("Lee M Sharrar",1,"confirmed",PRE,SHARRAR,
        "Find original Rice appointment and acting-dean records (including AGN file 104), Humble payroll or separation record, and the first military and OSS appointments.",
        ("humble-1934","humble-1940","humble-1943","court","rice-news","rice-book","cohen","oss-lee")),
    (422,1):("George Shaskan",4,AMB,ID,"The period stock-exchange directory names George Lincoln Shaskan, while another source names a different junior in finance. The printed LT and no middle initial do not distinguish them.",
        "Use signed rank, branch and full name to compare against contemporary military evidence before attributing stock-exchange or firm work.",
        ("exchange","finance-jr")),
    (422,2):("J P Shatto",4,U,ARCHIVE,"The printed initials and absent identifier do not bridge an exact person to earlier work.",
        "Recover both expanded names and the first appointment; do not choose a first name from initials alone.",()),
    (422,3):("Betty T Shattuck",4,U,ARCHIVE,"This unnumbered initialized filing lacks an independently corroborated employer or appointment.",
        "Seek the signed full name and named prior employer; keep Victor's file separate.",()),
    (422,4):("Victor C Shattuck",4,AMB,ID,"One literal Army candidate and a secondary grave-index lead lack an independent OSS bridge to this unnumbered filing.",
        "Find signed field and a dated service or employment record before attaching the candidate's earlier work.",()),
    (422,5):("James F Shaughnessy",4,H,OCC,"The exact protected field selects February 1943 Army intake from four literal Army leads. The statistical-clerk and compiler group names no office or company.",
        "Find his actual clerk employer and the first posting; keep Michael Q separate.",()),
    (422,6):("Michael Q Shaughnessy",4,AMB,ID,"No bounded literal candidate independently matches the unusual Q and a dated earlier posting. The neighboring James F record is not evidence.",
        "Read the signed name and dated working history, then check branch and affiliation.",()),
    (422,7):("Nathan Shaul",4,H,OCC,"The exact field dates a September 1942 Reserve entry and a civilian general-office clerk group. The printed T/4 is not the Reserve card's active-duty date.",
        "Locate the actual workplace, active-duty orders and OSS reporting rather than using the civilian category as a military job.",()),
    (422,8):("Robert S Shaul",4,H,OCC,SHAUL8,
        "Compare signed Shaul/Shaull, actual laboratory employer, duties and first posting.",()),
    (422,9):("William H Shaul",4,CONFLICT,ID,SHAUL9,
        "Compare the upper packet and signed service field; leave the other person's Army intake and the lower entry's evidence unattached.",()),
    (422,10):("William H Shaul",4,H,OCC,SHAUL10,
        "Obtain the original signature, work history and active posting to verify the typographical split and workplace.",()),
    (422,11):("George R Shaver",4,AMB,ID,"The seven-digit padded comparison misses. Its sole literal name lead does not independently identify an earlier job.",
        "Find the original field and two independent corroborators; do not borrow George Shaskan or John Shaver's history.",()),
    (422,12):("Talmage C Shaver",4,AMB,ID,"A single literal Army candidate lacks a protected field match and dated wartime linkage.",
        "Verify full name, actual work and first appointment before attaching the candidate.",()),
    (422,13):("Wanda Shaver",4,AMB,ID,"The unnumbered and uninitialized name lacks independently dated earlier work; namesake career leads are not corroborating identifiers.",
        "Request signed name, hiring paperwork and prewar work history.",()),
    (422,14):("Cautley N Shaw",4,H,TEMPORAL,SHAW,
        "Request No. 501 personnel records, Air Log registration or staff records and original British posting or liaison orders; leave the OSS relationship and exact assignment dates open.",
        ("gazette","oss-cautley","wilkinson","air-log","pdsa","farm-hall")),
    (422,15):("Constance C Shaw",4,U,ARCHIVE,"No securely dated pre-OSS job or appointment links to the initialized, unnumbered row.",
        "Obtain complete signed name and employment statement and corroborate the recruiting agency.",()),
    (422,16):("David C Shaw",4,AMB,ID,"Five literal Army leads, no printed field and no prior-employer bridge do not distinguish the record.",
        "Obtain signed identifiers and independent prior and wartime duty documents.",()),
    (422,17):("Earl B Shaw",4,AMB,ID,"Three literal Army leads cannot establish the identity of this unnumbered filing or an earlier workplace.",
        "Seek signed full name, agency or branch, and dated employment documents.",()),
    (422,18):("Ernest B Shaw",4,H,OCC,"The exact protected field selects the March 1943 Army entry. The meat-products group is not the name of a packinghouse, contractor or employer.",
        "Find the establishment and the first posting, then establish the OSS chronology.",()),
    (422,19):("Gustavus W Shaw",4,H,TEMPORAL,"The nonshared full-name match dates Army intake to May 1945. The record does not establish that its civilian-radio category was recorded before this person’s OSS relationship.",
        "Find original wartime orders and a civilian work statement; retain the late intake distinct from pre-OSS work.",()),
}
RANKS={(421,46):"Maj",(422,1):"LT",(422,7):"T/4",(422,19):"PVT"}
CARDS={(421,43):("311242","415",ENTRY),(422,5):("170243","136",ENTRY),(422,7):("020942","105",RES),
       (422,8):("060242","050",ENTRY),(422,9):("040143","170",ENTRY),(422,10):("080142","105",ENTRY),
       (422,18):("270343","809",ENTRY),(422,19):("220545","061",ENTRY)}
CONFLICTS={(422,8):("SHAULL","ROBERT","S"),(422,9):("KLINE","WILLIAM","H"),(422,10):("SHAUL","WIL","IAM","H")}
LITERALS={(421,43):1,(422,4):1,(422,5):4,(422,7):1,(422,11):1,(422,12):1,(422,16):5,(422,17):3,(422,18):2,(422,19):1}
MISS=(422,11)
CODES={(421,43):(173,"Weavers, textile"),(422,5):(171,"Statistical clerks and compilers"),
       (422,7):(171,"Clerks, general office"),(422,8):(171,"Laboratory technicians and assistants"),
       (422,10):(171,"Clerks, general office"),(422,18):(173,"Occupations in slaughtering and in preparation of meat products")}


def verify(db,archive):
    raw=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),coalesce(notes_raw,''),
        archive_location,last_name,first_name,middle_name_or_initial,suffix,coalesce(serial_number_normalized,'')
        FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert [tuple(x)[:6] for x in raw]==[(p,r,v[0],RANKS.get((p,r),""),"Squadro" if (p,r)==(422,14) else "",
                                         "230/86/40/04") for (p,r),v in ROWS.items()]
    ids,diag=plan(db,421,422,True)
    select={k:(v["page"],v["row"]) for k,v in diag.items() if (v["page"],v["row"]) in ROWS}
    assert set(select.values())==set(CARDS)|{MISS}
    assert all(not diag[k]["shared_identifier"] and diag[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if pos==MISS else "exact_eight_digit") for k,pos in select.items())
    seen={}
    for x in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        p=select.get((x.source_record_id,x.person_id))
        if p:
            assert p not in seen and x.alignment==("name_conflict" if p in CONFLICTS else "name_agrees")
            if p in CONFLICTS:
                assert tuple(_tokens(x.army_name))==CONFLICTS[p]
            seen[p]=(x.entry_date_code,x.occupation_code,x.card_layout)
    assert seen==CARDS
    counts={}
    for i in range(0,len(raw),12):
        probes={f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
                for p,r,_,_,_,_,s,f,m,x,v in raw[i:i+12]}
        hits=scan_name_leads_bounded(archive,probes)
        assert not any(v.saturated for v in hits.values())
        counts.update({tuple(map(int,k.split(":"))):len(v.leads) for k,v in hits.items() if v.leads})
    assert counts==LITERALS


def roles(p):
    if p==(421,46):
        return [result("rice","Rice Institute","Acting dean (reported in correspondence)","employment","medium",C,
                       "June 16, 1931 letter; term and appointment dates unknown",EARLY,
                       "Rachel Newman’s scholarly footnote identifies Sharrar as Acting Dean in a dated June 1931 letter to the Mexican president.",
                       "This is a locator to Archivo General de la Nación, not an inspection of the original letter. The acting role is separate from the earlier economics instruction.",
                       ("rice-book",),("cohen","rice-news"),field="named",location=("Houston","Texas","United States"))]
    if p==(422,14):
        return [
            result("squadron","501 (County of Gloucester) Squadron","Reported early Special Reserve officer candidate","military_assignment","medium",C,
                   "Discussed with early recruits of a squadron formed in 1929; personal posting date unknown",EARLY,
                   "Wilkinson includes Cautley Nasmyth Shaw among the early officer candidates discussed for No. 501 Squadron.",
                   "This does not establish his first posting or continuous service from the squadron's foundation. The Gazette independently confirms RAF Special Reserve status.",
                   ("wilkinson",),("gazette",),location=("Filton",None,"United Kingdom")),
            result(None,"Farm Hall","Wartime British intelligence site supervisor (reported)","government_assignment","medium",C,
                   "Wartime; local account places his arrival in 1942, transfer and end dates unconfirmed",OPEN,
                   "The PDSA account of Bruce Bonsey’s papers and a local history both identify Shaw in charge of the British wartime site at Farm Hall.",
                   "The accounts emphasize different service connections (SIS and SOE), which may overlap. Farm Hall is a workplace, not a payroll entity or evidence of OSS employment.",
                   ("pdsa","farm-hall"),("oss-cautley",),location=("Godmanchester",None,"United Kingdom")),
        ]
    if p not in CARDS or p==(422,9):
        return []
    day=historical_entry_date(CARDS[p][0])
    reserve=CARDS[p][2]==RES
    event="Enlisted Reserve Corps entry" if reserve else "Army intake"
    timing=("Reserve entry is not active duty or an OSS reporting date." if reserve else
            "The reported May 1945 intake is not proven to precede this individual’s OSS activity." if p==(422,19) else
            "The card does not date the first posting or OSS assignment.")
    basis=EARLY if day<"1942-06-13" else OPEN
    out=[result("army","U.S. Army",event+"; first posting not established","military_assignment","high",A,
                "Dated personnel-card event only",basis,f"The reviewed card dates {event} to {day}.",timing,
                ("army","tech"),start=day)]
    if p in CODES:
        page,label=CODES[p]
        out.append(result(None,None,label,"unknown","medium",A,"Civilian classification recorded at intake",basis,
                          f"The codebook identifies the civilian group {label}.",
                          "No named employer, dated prior job or military posting is implied by the category.",("army",f"code{page}")))
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Review completion precedes its start.")
    db.row_factory=sqlite3.Row
    verify(db,archive)
    old={421:load_old("evidence-page421-shapiro-sharrar-review_batch-863_2026-10-17.json"),
         422:load_old("evidence-page422-shaskan-shaw-review_batch-864_2026-10-17.json")}
    doris=load_old("evidence_institutional-pathways_batch-014_2026-07-29.json")
    prior={s["key"]:s for b in old.values() for s in b["sources"]}
    idx,army,tech,code=official()
    outlines={
        421:(
            ("doris-cia","https://www.cia.gov/stories/story/glorious-amateurs-of-oss-sisterhood-of-spies/",
             "The Glorious Amateurs of OSS: A Sisterhood of Spies",None,"Central Intelligence Agency",None,
             "Doris Sharrar Bohrer section; graduation, civil service examination and OSS typing-pool appointment",A),
            ("doris-obituary","https://www.washingtonpost.com/local/obituaries/doris-bohrer-an-american-spy-in-world-war-ii-and-the-cold-war-dies-at-93/2016/08/18/000d43d0-63de-11e6-96c0-37533479f3f5_story.html",
             "Doris Bohrer obituary","Bart Barnes","The Washington Post","2016-08-18",
             "Opening chronology and full-name paragraph: Doris Arlene Sharrar, Montgomery Blair class of 1940",C),
            ("doris-interview","https://www.washingtonpost.com/local/decades-after-duty-in-the-oss-and-cia-spy-girls-find-each-other-in-retirement/2011/05/28/AG2xvZmH_story.html",
             "Decades after duty in the OSS and CIA","Ian Shapira","The Washington Post","2011-05-28",
             "Bohrer interview: high-school graduation, 1942 civil-service examination and first OSS job call",C),
            ("humble-1934",OIL_1934_40+"#page=51","Humble Legal Department correspondence: Holderrieth lease","Humble Oil & Refining Company",
             "Texas General Land Office","1934-11-09","PDF image 51; Sharrar in printed Legal Department roster",A),
            ("humble-1940",OIL_1934_40+"#page=92","Humble Legal Department correspondence: State Lease No. 18,837","Humble Oil & Refining Company",
             "Texas General Land Office","1940-03-04","PDF image 92; Sharrar in printed letterhead. Image 70 is a different letter.",A),
            ("humble-1943",OIL_1943+"#page=26","Humble Legal Department correspondence: Booth matter","Humble Oil & Refining Company",
             "Texas General Land Office","1943-05-12","PDF image 26; name on legal department letterhead, not a payroll or separation record",A),
            ("court","https://case-law.vlex.com/vid/texas-employers-ins-ass-892165564",
             "Texas Employers Insurance Association v. Humble Oil & Refining Co.","Texas Court of Civil Appeals",
             "South Western Reporter, 103 S.W.2d 818 (public reproduction)","1937","Counsel listing names Lee M. Sharrar for Humble",A),
            ("rice-book","https://www.degruyterbrill.com/document/doi/10.1525/9780520412743-014/pdf#page=20",
             "The Future in Their Hands: Making Mexico’s Foreign-Educated Elite, Chapter 3 notes","Rachel Newman",
             "University of California Press","2026-05","Printed p. 166, note 94: Lee M. Sharrar, Acting Dean, to Pascual Ortiz Rubio, June 16, 1931; AGN, Presidentes, Pascual Ortiz Rubio, file 104",C),
            ("cohen","https://www.anneswansondesign.com/wp3/wp-content/uploads/2008/09/Cohen_booklet_web.pdf#page=14",
             "Robert and Agnes Cohen House: The Rice University Faculty Club",None,
             "Rice University Faculty Club history (digital reproduction)",None,"Printed p. 12 cites Cohen to Sharrar, May 27, 1929, box 4 folder 1; contextual only",B),
        ),
        422:(
            ("exchange","https://fraser.stlouisfed.org/files/docs/publications/rmbd/rmbd_1940first_11_investmentbankersassociationofamerica.pdf#page=22",
             "Rand McNally Bankers Directory, First 1940 Edition: New York Stock Exchange members","Rand McNally",
             "Federal Reserve Bank of St. Louis (FRASER)","1940","PDF image 22; candidate George Lincoln Shaskan only; no independent link to the indexed lieutenant",C),
            ("finance-jr","https://fraser.stlouisfed.org/files/docs/publications/cfc/cfc_19500720.pdf#page=5",
             "Commercial and Financial Chronicle: Analysis of Wartime Stock Market Behavior","George F. Shaskan Jr. and coauthor",
             "Federal Reserve Bank of St. Louis (FRASER)","1950-07-20","PDF image 5; distinct initialized author, not a prior employer source",C),
            ("wilkinson",RAF_STUDY,"The Territorial Air Force 1925–1957: Officer Class and Recruitment","Frances Louise Wilkinson",
             "University of Wolverhampton","2017-01","PDF image 134, subsection on 501 (County of Gloucester) Squadron and early candidates",C),
            ("air-log","https://www.britishaviation-ptp.com/Companies/C/comper_production.html","Comper production register",None,
             "British Aviation Projects to Production",None,"G-ABJR entry names F/O Cautley Nasmyth-Shaw and Air Log Co Ltd; does not give an employment contract or date",C),
            ("pdsa","https://www.pdsa.org.uk/what-we-do/animal-awards-programme/pdsa-commendation/spy-dog-crommie",
             "PDSA Commendation: Crommie",None,"People’s Dispensary for Sick Animals",None,
             "Identifies Shaw and Farm Hall from historical research using Bruce Bonsey papers; describes an SIS site",B),
            ("farm-hall","https://www.jermynstreettheatre.co.uk/2023/03/the-history-of-farm-hall/",
             "The History of Farm Hall",None,"Jermyn Street Theatre","2023-03-07",
             "Local historical overview naming Shaw and the wartime location, describes an SOE connection; exact service and transfer require primary records",D),
        ),
    }
    sh={421:{"rice-news":"cisco-daily-news-sharrar-b863","oss-lee":"nara-m1934-sharrar-b863"},
        422:{"gazette":"london-gazette-cautley-b864","oss-cautley":"nara-jfk-cautley-b864"}}
    fields=("sources","organizations","affiliations","claims","person_updates","research_attempts")
    out=dict(bundle_version=P+"v1",reviewer="Before OSS: Box 700 documentary review",**{k:[] for k in fields})
    for pg,bounds in ((421,(43,46)),(422,(1,19))):
        p=P+f"p{pg}-"
        docs=[dict(index_doc(idx,p,pg,bounds[0],BOX),locator=f"Printed p. {pg}, rows {bounds[0]}–{bounds[1]}; location 230/86/40/04"),
              dict(army,key=p+"army",locator=f"Box 700, printed p. {pg}; protected fields withheld"),
              dict(tech,key=p+"tech",locator="PDF images 44–46; regular and Reserve intake, date and occupation fields")]
        for page in sorted({c for (g,_),(c,_) in CODES.items() if g==pg}):
            docs.append(dict(code,key=p+f"code{page}",stable_url=code["stable_url"]+f"#page={page}",
                             locator=f"PDF image {page}; "+", ".join(dict.fromkeys(t for (g,_),(c,t) in CODES.items() if g==pg and c==page))))
        docs.extend(dict(prior[k],key=p+alias) for alias,k in sh[pg].items())
        docs.extend(source(p+k,url,title,author,repo,dt,loc,q) for k,url,title,author,repo,dt,loc,q in outlines[pg])
        orgs=organizations(db,pg,p)
        variants={(421,45):["Doris Arlene Sharrar","Doris Sharrar Bohrer","Doris Bohrer"],
                  (422,8):["Robert S. Shaull"],(422,14):["Cautley Nasmyth Shaw","Cautley Nasmyth-Shaw"]}
        cases={r:(n,BOX,{(421,46):PRE,(422,14):DONE}.get((g,r),ARCHIVE),count,status,disposition,variants.get((g,r)),
                  why,f"Box {BOX}: {follow}",tuple(dict.fromkeys((*refs,"army"))),roles((g,r)))
               for (g,r),(n,count,status,disposition,why,follow,refs) in ROWS.items() if g==pg}
        part=assemble(db,started,completed,docs,orgs,cases,prefix=p,reviewer=out["reviewer"],page=pg,access_date=DATE)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            n,_,i,_,why,*_=ROWS[pg,r]
            a.update(query_variant_type="box700_documentary_review",
                     query_text=f"{n}: printed index, exact and bounded Army name tests, official records and earlier employment or affiliation sources.",
                     rejection_reasons=why,candidate_sources_rejected=int(i in {U,AMB,CONFLICT} or (pg,r) in CONFLICTS or (pg,r)==(422,14)))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        revise(part,pg,p,(old[pg],doris) if pg==421 else (old[pg],))
        for f in fields:
            out[f].extend(part[f])
    return out


def organizations(db,pg,p):
    orgs=[existing_org(db,p+"army",ARMY_ID)]
    if pg==421:
        rice="72f38268-23e6-5516-b87c-41b7a8bae55d"
        orgs.extend(existing_org(db,k,i) for k,i in (
            (p+"rice",rice),("rice-institute-b863",rice),("humble-oil-b863","deb2e927-5307-5039-976d-17b57ca457a5"),
            ("montgomery-blair-high-school","f87a180b-5196-5420-a4aa-9ce3ce375717")))
    else:
        orgs.append(dict(key=p+"squadron",canonical_name="No. 501 (County of Gloucester) Squadron, RAF",
                         historical_name="501 (County of Gloucester) Squadron",organization_type="air force squadron",
                         sector="military",city="Filton",country="United Kingdom",
                         normalization_notes="The early squadron at Filton as discussed in Wilkinson's study. Not the same as a generic Special Reserve affiliation."))
    return orgs


def revise(part,pg,p,old):
    def add(kind,name,**edits):
        val,=(r for bundle in old for r in bundle[kind] if r["key"]==name)
        part[kind].append(dict(val,**edits))
    def links(*keys,context=()):
        return [dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]
    if pg==421:
        add("affiliations","doris-sharrar-montgomery-blair-student",role_title="High-school student; 1940 graduate",
            date_precision="Graduation in 1940; first enrollment date not given",source_quality=A,
            research_notes="The sources place the civil-service exam and first OSS contact later. Neither the school nor the exam is a named employer, and the 1940–42 interval is not filled by inference.")
        add("claims","other-doris-sharrar-montgomery-blair",source_quality=A,
            evidence_paraphrase="The CIA biography and the separately published obituary identify Sharrar as a 1940 Montgomery Blair High School graduate.",
            sources=links("doris-cia","doris-obituary",context=("doris-interview",)))
        add("claims","identity-doris-sharrar-batch014",
            identity_match_assessment=ROWS[(421,45)][4],
            match_notes="The published full name Doris Arlene Sharrar supplies the printed A; the separately indexed Sharrai is not merged.",
            sources=links("index","doris-cia","doris-obituary",context=("doris-interview",)))
        add("affiliations","lee-sharrar-humble-b863",end_date=None,employer_name_status="named",
            date_precision="Named on legal letterheads dated November 9, 1934, March 4, 1940 and May 12, 1943; counsel in 1937 case.",
            last_civilian_pre_service=False,research_notes=SHARRAR)
        add("claims","lee-sharrar-humble-employment-b863",claim_type="other_pre_oss_affiliation",
            claim_text="Lee M. Sharrar worked as counsel for Humble Oil & Refining Company; dated letterheads also list him on its legal staff.",
            evidence_paraphrase="The 1937 case identifies Sharrar for Humble. The company's 1934, 1940 and 1943 letters name him in the legal department roster.",
            temporal_assessment="The early sources document prewar work. Letterhead can outlast appointment; the 1943 usage does not prove uninterrupted service, a separation date or last civilian role.",
            match_notes="Retain the historical company, not a successor. March 1940 anchor corrected to physical PDF image 92.",
            sources=links("humble-1934","court","humble-1940","humble-1943",context=("oss-lee",)))
        add("affiliations","lee-sharrar-rice-b863",employer_name_status="named")
        add("claims","lee-sharrar-rice-employment-b863",sources=links("rice-news",context=("rice-book","cohen","oss-lee")))
    else:
        add("claims","identity-cautley-n-shaw-b864",identity_match_assessment=SHAW,match_notes=SHAW,
            sources=links("index","gazette","oss-cautley",context=("wilkinson","pdsa","air-log")))
        for key,assessment in (("identity-robert-s-shaul-b864",SHAUL8),("identity-william-h-shaul-b864",SHAUL10)):
            add("claims",key,identity_match_assessment=assessment,match_notes=assessment,
                sources=links("index","army",context=("tech",)))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument("--"+key,type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
