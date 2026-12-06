"""Review Box 687; record documented employment without merging similar filings."""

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
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN

DATE, BOX, P = "2026-12-06", 687, "b1423-box687-"
OUT = ROOT / f"research/evidence-box687-closeout_batch-1423_{DATE}.json"
REVIEWER = "Before OSS: Box 687 documentary review"
H, U, X, PR, CONF = "high_confidence", "unresolved", "conflicting", "probable", "confirmed"
ID, CON, VER = "needs_identity_review", "conflicting_sources", "verified_employer_found"
EARLIER = "documented_prewar_employer_found"
CARL = ("Schorske's first-person Haskins lecture describes his Harvard History I graduate teaching assistantship in 1940. "
        "Princeton's biography links the same scholar to wartime OSS service. The lecture retrospectively uses the OSS name before Pearl Harbor; "
        "the exact predecessor appointment or last paid Harvard duties are not established by that wording.")
FRANK = ("The distinctive wine importer's name, direct prewar New Yorker bylines, contemporary trade coverage and Berkeley interview align with "
         "the existing documented OSS biography. The New Yorker work and the importing enterprise were separate; a byline is not payroll evidence.")
ELIZ = ("The 1943 Kappa Kappa Gamma periodical reports Elizabeth Rorke's marriage under the Schorske name; a later obituary dates it to 1942. "
        "The link from this named person to the specific P-I filing remains probable without a signed personnel paper. The PDF places P-I in the "
        "middle-initial column; it is not a confirmed expansion, rank, or job clue.")
ANTON = ("The museum biography and cataloged personal records connect Anton Bernard Schrader to the printed name, the paid food-supply "
         "appointment, and later OSS service. The earlier Utrecht study is education. A British-service authorization does not date actual duty.")

# Name, grade, original disposition and attempt count, identity, new disposition, evidence, aliases, assessment, follow-up.
ROWS = {
    (414,28):("Silverius W Schon","PVT",ARCHIVE,1,U,ARCHIVE,(),None,
        "The complete field and initialized literal checks miss. Neither an accented spelling nor a separate surname is established.",
        "Find the signed service and prewar work statement; preserve the distinct storage location."),
    (414,29):("Marcel H Schonaers","CAF-9",ARCHIVE,1,U,ID,(),None,
        "The clipped print note Schonae is preserved. Similarity to Marcel H. Schovaers does not prove duplication or employment.",
        "Inspect both jackets and verify names and dates independently."),
    (414,30):("Otto P Schonfield","PFC",ARCHIVE,1,U,ID,(),None,
        "The PFC's nonshared field misses. The adjacent first lieutenant has a different field and no supporting promotion or duplication record.",
        "Check both signed jackets; do not combine career histories."),
    (414,31):("Otto P Schonfield","1ST LT",ARCHIVE,1,U,ID,(),None,
        "The shortened comparison misses. No dated commission or promotion bridges this lieutenant to the neighboring private first class.",
        "Find the signed rank and field and a second independent identity fact."),
    (414,32):("Francis A Schooley","PVT",ARCHIVE,1,U,ARCHIVE,(),None,
        "The full identifier comparison and the literal probe miss; same-surname namesakes do not supply a unit or a job.",
        "Locate the signed full field and a dated civilian work or assignment record."),
    (414,33):("Frank Schoonmaker","",VER,1,H,VER,("martini","wsj","wine1933","wine1935","trade1937","lichine"),None,FRANK,
        "Find importing-company formation and exact wartime transition dates, and any magazine contract. Do not equate published authorship with staff employment."),
    (414,34):("William C Schor","PVT",ARCHIVE,1,H,TEMPORAL,(),["William C. Schor Jr."],
        "The nonshared exact field selects a February 1943 Army entry with Jr. and a wholesale managers category. The literal unsuffixed form does not supply another candidate.",
        "Verify the signed suffix, named wholesaler, and original assignment."),
    (414,35):("Carl E Schorske","LT",ARCHIVE,3,H,EARLIER,("haskins","princeton","public-books","timeline"),["Carl Emil Schorske"],CARL,
        "Find the Harvard appointment and end of duties and the first federal personnel action; distinguish a predecessor agency from the later OSS name."),
    (414,36):("Elizabeth P-I Schorske","",ARCHIVE,1,PR,ID,("guardian","kkg","latimes"),None,ELIZ,
        "Find the signed employment or wartime appointment under either name rather than assigning another person's job."),
    (414,37):("Lawrence S Schottenham","PFC",ARCHIVE,1,X,CON,(),None,
        "The exact protected field selects a substantially different initialized name. The literal check returns no matching card.",
        "Compare the signed jacket with the original service document; withhold the alternate card's data."),
    (414,38):("Henri Schouler","S/LT",ARCHIVE,1,H,ARCHIVE,("schouler",),None,
        "The distinctive name, French annotation, compatible officer grade and archival-source chronology identify the Allied officer. The documented 1944 duty does not give earlier civilian work or a prior unit.",
        "Seek the service-file appointment and dated previous occupation in the original French record."),
    (414,39):("Peter Schouvaloff","1ST LT",ARCHIVE,1,U,ARCHIVE,(),None,
        "The unnumbered lieutenant lacks a branch or independent service link. Later civil-record spellings are not evidence of earlier work.",
        "Obtain the signed or transliterated full name and first documented military or civilian assignment."),
    (414,40):("Emile Schouwer","LT",ARCHIVE,1,H,ARCHIVE,("shd","awards"),["Émile Schouwer"],
        "The French lieutenant and distinctive name appear in a defense archive reference and an OSS award list. The award is wartime recognition, not a prior posting or employer.",
        "Read the cited defense file for the earliest military or civilian status and exact dates."),
    (414,41):("Marcel H Schovaers","",ARCHIVE,1,U,ID,(),None,
        "A similarly named burial transcription and the neighboring Schonaers filing do not establish identity. Neither supplies a protected identifier or direct personnel link.",
        "Compare both jackets and corroborating chronology. Do not import another Marcel's employer."),
    (414,42):("Anton B Schrader","",EARLIER,1,CONF,EARLIER,("museum",),None,ANTON,
        "Check the signed Utrecht and civilian payroll records and the actual pre-OSS British assignment, if any."),
    (414,43):("Robert C Schrader","PFC",ARCHIVE,1,H,ARCHIVE,("timeline",),None,
        "The full field identifies the July 1946 Army card, not the other literal lead. The card is after OSS dissolution and cannot provide earlier military duty or occupation.",
        "Find original wartime assignment and earlier workplace; do not combine with Anton Schrader."),
    (414,44):("Jack H Schramm","PVT",ARCHIVE,1,H,TEMPORAL,(),None,
        "The exact field and initialized name select December 1942 Army intake, with a general industry clerks category. There is no named company or first posting.",
        "Find a named civilian office and signed military dates."),
    (414,45):("William J Schreck","CPL",ARCHIVE,1,H,TEMPORAL,(),None,
        "Only the exact field selects the October 1943 intake from four literal candidates. The carpenters category does not name an employer.",
        "Find earlier journeyman work, contractor or workplace and actual OSS date from signed sources."),
    (414,46):("Dale F Schreckengost","PFC",ARCHIVE,1,U,ARCHIVE,(),None,
        "No exact field or bounded literal card establishes early duty. The rare spelling is not permission to substitute other Schreckengost biographies.",
        "Inspect the original protected field and dated earlier employment or duty."),
    (415,1):("Joseph Schreiber","PVT",ARCHIVE,2,H,TEMPORAL,(),["Joseph J. Schreiber"],
        "The exact complete field selects the Army form with J., June 1943 intake and a broad managers and officials category. The four bare-name matches remain unrelated leads.",
        "Find the signed middle name, actual business and first assignment."),
    (415,2):("Morris Schreibman","CPL",ARCHIVE,2,U,ID,(),None,
        "The shorter field misses and two literal Army leads remain unbridged. Neither occupational code can be assigned.",
        "Verify the signed full field and dated first posting."),
    (415,3):("Henry T Schreier","PFC",ARCHIVE,2,H,ARCHIVE,("timeline",),None,
        "The exact named Army card is dated September 1946, after OSS dissolution. It supplements the identity only; its job and entry date are not pre-OSS evidence.",
        "Find actual wartime entry and authenticated earlier civil work."),
    (415,4):("Samuel A Schreiner","1ST LT",ARCHIVE,2,U,ID,(),None,
        "The first of three similarly named officers has its own protected field. No exact link or commission identifies it as either other row.",
        "Compare all three jackets without importing another row's Army card."),
    (415,5):("Samuel A Schreiner","1ST LT",ARCHIVE,2,U,ID,(),None,
        "The second filing has its own protected field. Neither identical printed name nor equal grade proves a duplicate.",
        "Find a signed original commission and separate first posting."),
    (415,6):("Samuel A Schreiner","1ST LT",ARCHIVE,2,H,TEMPORAL,(),["Samuel A. Schreiner Jr."],
        "Only the third filed officer has the exact Army bridge, to the Jr. form and a July 1943 card with a general office clerks category.",
        "Verify the commission and first named employing office; keep the other two filings separate."),
}

CARDS = {
    (414,34):("name_agrees","260243","073"),(414,37):("name_conflict","100144","540"),
    (414,43):("name_agrees","060746","245"),(414,44):("name_agrees","081242","118"),
    (414,45):("name_agrees","151043","525"),(415,1):("name_agrees","110643","097"),
    (415,3):("name_agrees","230946","345"),(415,6):("name_agrees","310743","105"),
}
EXACT_MISSES={(414,28),(414,30),(414,32),(414,46)}
SHORT_MISSES={(414,31),(415,2)}
LITERAL={(414,43):2,(414,44):1,(414,45):4,(415,1):4,(415,2):2,(415,3):1}
CODES={
    (414,34):(171,"Wholesale managers"),
    (414,44):(171,"General industry clerks"),
    (414,45):(174,"Carpenters"),
    (415,1):(171,"Managers and officials, not elsewhere classified"),
    (415,6):(171,"Clerks, general office"),
}
NOTES={(414,29):"Schonae",(414,38):"French",(414,40):"French"}


def verify(db,archive):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
      coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(*k,*v[:2],NOTES.get(k,""),"230/86/40/02" if k==(414,28) else "230/86/40/03")
                     for k,v in ROWS.items()]
    assert db.execute("""SELECT middle_initial_raw,coalesce(rank_raw,'') FROM source_records
        WHERE source_page=414 AND source_row_number=36""").fetchone()==("P-I","")
    for page,positions in ((414,(29,41)),(414,(30,31)),(415,(4,5,6))):
        markers=",".join("?" for _ in positions)
        links=db.execute(f"""SELECT l.person_id,r.serial_number_normalized FROM source_records r
          JOIN person_source_links l USING(source_record_id) WHERE r.source_page=? AND r.source_row_number IN ({markers})""",
          (page,*positions)).fetchall()
        assert len({p for p,_ in links})==len(positions)
        if page==415 or positions==(30,31):
            assert all(number for _,number in links) and len({n for _,n in links})==len(positions)
    ids,report=plan(db,414,415,True)
    selected={k:(v["page"],v["row"]) for k,v in report.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|EXACT_MISSES|SHORT_MISSES
    assert all(not report[k]["shared_identifier"] and report[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if pos in SHORT_MISSES else "exact_eight_digit")
               for k,pos in selected.items())
    checked={}
    spellings={(414,34):("SCHOR","WILLIAM","C","JR"),(415,1):("SCHREIBER","JOSEPH","J"),
               (415,6):("SCHREINER","SAMUEL","A","JR")}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if pos:=selected.get((card.source_record_id,card.person_id)):
            assert card.card_layout==ENTRY and pos not in checked
            checked[pos]=(card.alignment,card.entry_date_code,card.occupation_code)
            if pos in spellings:
                assert tuple(_tokens(card.army_name))==spellings[pos]
    assert checked==CARDS
    raw=db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
      coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    probes={}
    for offset in (0,14):
        probes.update(scan_name_leads_bounded(archive,{f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
             for p,r,s,f,m,x,v in raw[offset:offset+14]}))
    assert not any(v.saturated for v in probes.values())
    assert {tuple(map(int,k.split(":"))):len(v.leads) for k,v in probes.items() if v.leads}==LITERAL


def bibliography(p,page,b019,b849):
    idx,army,tech,code=official()
    docs=[
        dict(index_doc(idx,p,page,min(r for pg,r in ROWS if page==pg),BOX),
             locator=("Printed p. 414, rows 28–46, Box 687. Row 28 at 230/86/40/02; rows 29–46 at 230/86/40/03"
                      if page==414 else "Printed p. 415, rows 1–6; Box 687 at 230/86/40/03")),
        dict(army,key=p+"army",locator="Box 687 protected-field review and bounded literal-name comparison"),
        dict(tech,key=p+"tech",locator="Army intake card fields and civilian occupational groups"),
        source(p+"timeline","https://www.archives.gov/research/military/ww2/oss/timeline","Office of Strategic Services: Timeline",
            "National Archives","National Archives and Records Administration",None,
            "Establishment June 1942 and dissolution October 1, 1945",A),
    ]
    def old(new,key,bundle):
        doc,=(s for s in bundle["sources"] if s["key"]==key)
        docs.append(dict(doc,key=p+new))
    if page==414:
        for new,key in (
            ("martini","berkeley-martini-schoonmaker-b849"),("wsj","wsj-schoonmaker-b849"),("museum","museum-schrader-b849"),
            ("guardian","guardian-elizabeth-schorske-b849"),("schouler","cnd-schouler-b849"),
            ("shd","shd-schouwer-b849"),("awards","oss-awards-schouwer-b849")):
            old(new,key,b849)
        for new,key in (("princeton","princeton-carl-schorske-obituary"),("public-books","public-books-carl-schorske-century")):
            old(new,key,b019)
        docs.extend([
            source(p+"haskins","https://www.acls.org/wp-content/uploads/2021/11/Haskins_1987_CarlSchorske.pdf#page=13",
                "A Life of Learning (1987 Charles Homer Haskins Lecture)","Carl E. Schorske","American Council of Learned Societies","1987",
                "PDF images 13–14; first-person 1940 graduate teaching assistantship and retrospective description of joining R&A",B),
            source(p+"wine1933","https://www.newyorker.com/magazine/1933/11/18/moselle-and-rhine-wines",
                "Moselle and Rhine Wines","Frank Schoonmaker","The New Yorker","1933",
                "Byline and print issue archive; wine writing, not a staff appointment",C),
            source(p+"wine1935","https://www.newyorker.com/magazine/1935/02/02/wines-and-liquors",
                "Wines and Liquors","Frank Schoonmaker","The New Yorker","1935",
                "Byline and print issue archive; wine writing, not a staff appointment",C),
            source(p+"trade1937","https://www.newyorker.com/magazine/1937/10/02/markets-and-menus",
                "Markets and Menus",None,"The New Yorker","1937-10-02",
                "Print issue's wine column names Schoonmaker as a seller; not cited as his own byline",C),
            source(p+"lichine","https://www.newyorker.com/magazine/1958/05/17/a-dreamer-of-wine",
                "A Dreamer of Wine-I",None,"The New Yorker","1958",
                "Profile of Alexis Lichine, including his 1938 firm appointment and 1942 suspension of firm operations",C),
            source(p+"kkg","https://wiki.kkg.org/images/7/77/THE_KEY_VOL_60_NO_3_OCT_1943.pdf#page=68",
                "The Key, volume 60, number 3",None,"Kappa Kappa Gamma","1943-10",
                "PDF image 68, marriage notices; name chronology only",C),
            source(p+"latimes","https://www.latimes.com/local/obituaries/la-me-carl-schorske-20150919-story.html",
                "Carl E. Schorske dies at 100; Pulitzer-winning historian taught at Berkeley and Princeton",None,
                "Los Angeles Times","2015-09-19","Biographical section; Elizabeth Rorke named in 1942 marriage",C),
        ])
    for pg in sorted({pg for pos,(pg,_) in CODES.items() if pos[0]==page}):
        labels=", ".join(label for pos,(image,label) in CODES.items() if pos[0]==page and image==pg)
        docs.append(dict(code,key=p+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {labels}"))
    return docs


def organizations(p,page,db):
    orgs=[existing_org(db,p+"army",ARMY_ID)]
    if page==414:
        for key,oid in (
            (p+"harvard","45ddf347-21c6-59f5-a8ae-517418adf941"),
            (p+"columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5"),
            (p+"new-yorker","d952a5bf-420f-5b7e-8c11-2bfa39fccfed"),
            ("frank-schoonmaker-selections-b849","5eaee38c-7890-5b70-be4c-8f6a2df5500a"),
        ):
            orgs.append(existing_org(db,key,oid))
        orgs.append(dict(key=p+"utrecht",canonical_name="Utrecht University",historical_name="Rijksuniversiteit Utrecht",
            organization_type="university",sector="academia_and_research",city="Utrecht",country="Netherlands",
            normalization_notes="The museum uses the historical Dutch name. Student status does not establish employment."))
    return orgs


def roles(page,row):
    pos=page,row
    if pos==(414,33):
        return [result("new-yorker","The New Yorker","Wine writer and contributor","professional_affiliation","high",C,
                "Bylines documented in 1933 and 1935; contributor contract dates not established",EARLY,
                "The magazine credits Schoonmaker with wine writing in its 1933 and 1935 issues.",
                "Bylines support the published contributor role, not a salaried staff job or the last affiliation before OSS.",
                ("wine1933","wine1935"),start="1933",location=("New York","New York","United States"))]
    if pos==(414,35):
        return [
            result("harvard","Harvard University","Graduate teaching assistant, History I","employment","high",B,
                "Teaching documented in 1940; complete appointment dates unknown",EARLY,
                "Schorske's ACLS lecture identifies his 1940 graduate teaching assistantship in Harvard's History I.",
                "This is a named teaching position distinct from his studies; no exact paid end date or immediate handoff from teaching is asserted.",
                ("haskins",),("princeton","public-books"),field="named",location=("Cambridge","Massachusetts","United States")),
            result("columbia","Columbia University","Undergraduate history student","student","high",B,
                "Degree in 1936; continuous enrollment dates not inferred",EARLY,
                "The first-person lecture and Princeton's biography trace his undergraduate study at Columbia before Harvard.",
                "This is education, not evidence that Columbia employed him.",("haskins","princeton"),
                end="1936",location=("New York","New York","United States")),
        ]
    if pos==(414,42):
        return [result("utrecht","Rijksuniversiteit Utrecht","Student of Indology","student","high",B,
                "Study begun in 1939; degree completion not established",EARLY,
                "The museum biography places Schrader at Utrecht in 1939 studying Indology before his documented government appointment.",
                "Student status is distinct from his paid food-supply bureau role. No university job or degree completion is inferred.",
                ("museum",),start="1939",location=("Utrecht",None,"Netherlands"))]
    if pos not in CODES:
        return []
    _,raw_date,_=CARDS[pos]
    day=historical_entry_date(raw_date)
    pg,label=CODES[pos]
    return [
        result("army","U.S. Army","Army intake; first posting not established","military_assignment","high",A,
            "Intake date only; first duty and OSS transfer not determined",OPEN,
            f"The reviewed full Army field records Army intake on {day}.",
            "Army intake is not a first posting, promotion or OSS-transfer date.",("army","tech"),start=day),
        result(None,None,label,"unknown","medium",A,"Civilian group on the Army intake card",OPEN,
            f"The Army card records the civilian category: {label}.",
            "The group code does not identify a named employer, narrower job, or last civilian position.",("army",f"code{pg}")),
    ]


def refine(part,p,b849):
    existing,=(a for a in b849["affiliations"] if a["key"]=="frank-schoonmaker-company-b849")
    notes=("The 1937 issue names the importing business and a later profile documents its prewar staffing and 1942 suspension. "
           "The oral history and biographical account place the company before OSS. A dated publication does not supply the exact start of his contract or departure.")
    part["affiliations"].append(dict(existing,
        date_precision="Operating by 1937; the business suspended operations in 1942; exact OSS handoff not dated",research_notes=notes))
    for key,statement in (
        ("immediate-frank-schoonmaker-b849","Schoonmaker ran his wine-importing business before leaving for wartime OSS service."),
        ("last-civilian-frank-schoonmaker-b849","Frank Schoonmaker Selections was his last documented civilian business before OSS service."),
    ):
        original,=(c for c in b849["claims"] if c["key"]==key)
        part["claims"].append(dict(original,claim_text=statement,identity_match_assessment=FRANK,match_notes=FRANK,
            evidence_paraphrase="Contemporary coverage identifies the company in 1937. A later profile dates its suspension to 1942; the oral history and biography give the wartime sequence.",
            temporal_assessment=notes,sources=[dict(source_key=p+k) for k in ("martini","wsj","trade1937","lichine")]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    b019=json.loads((ROOT/"research/evidence_scholars-and-wartime-pathways_batch-019_2026-07-29.json").read_text(encoding="utf-8"))
    b849=json.loads((ROOT/"research/evidence-page414-schofield-schreckengost-review_batch-849_2026-10-16.json").read_text(encoding="utf-8"))
    out=dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (414,415):
        p=P+f"p{page}-"
        cases={r:(n,BOX,old,count,i,status,variants,match,f"Box {BOX}: {step}",("army",*refs),roles(pg,r))
               for (pg,r),(n,_,old,count,i,status,refs,variants,match,step) in ROWS.items() if pg==page}
        docs=bibliography(p,page,b019,b849)
        part=assemble(db,started,completed,docs,organizations(p,page,db),cases,
                      prefix=p,reviewer=REVIEWER,page=page,access_date=DATE)
        preserve=("martini","wsj","schouler","shd","awards")
        prior_dates={d["key"]:d["access_date"] for d in docs if d["key"] in {p+k for k in preserve}}
        for d in part["sources"]:
            if d["key"] in prior_dates:
                d["access_date"]=prior_dates[d["key"]]
        if page==414:
            refine(part,p,b849)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            n,_,_,_,ident,_,_,_,match,_=ROWS[(page,r)]
            a.update(query_variant_type="box687_documentary_review",
                     query_text=f"{n}: printed filing, protected Army comparison where eligible and dated pre-OSS work or service.",
                     rejection_reasons=match,
                     candidate_sources_rejected=int(ident in {U,X,PR} or (page,r) in {(414,43),(415,1),(415,3)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[key].extend(part[key])
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument(f"--{key}",type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
