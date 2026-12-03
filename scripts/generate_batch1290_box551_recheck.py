"""Recheck the 21 Box 551 profiles, including documented Free Thai pathways."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1281_box542_recheck import OLD
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
BOX = 551
OUT = ROOT / f"research/evidence-box551-recheck_batch-1290_{DATE}.json"
C = "C_reputable_contemporary_or_scholarly"
PRIDI = "https://pridi.or.th/th/content/2022/08/1210"
PRIDI_FIRST = "https://pridi.or.th/th/content/2025/02/2354"
MEMOIR = "https://pridi.or.th/th/content/2021/12/909"
THAI_HISTORY = "https://mgronline.com/onlinesection/detail/9590000033103"
CAMBRIDGE = "https://assets.cambridge.org/052183/6018/index/0521836018_index.pdf#page=1"
POLISH = "https://archiwum.ipn.gov.pl/download/1/18434/1-34074.pdf#page=108"
ROLLINS = "https://blogs.rollins.edu/libraryarchives/2023/05/11/in-remembrance-gold-stars-of-rollins-during-the-armed-conflicts-of-the-twentieth-century/"
HARVARD_ID = "45ddf347-21c6-59f5-a8ae-517418adf941"

CASES = {
    (337,33): Case("A Napombejara",(0,0,0),"probable",IDENTITY,
        "The printed surname fits the romanization Na Pombejara. Reynolds cross-references Anonda na Pombejara with Anon na Phomphet. Independent Free Thai history puts that candidate with the U.S. group and OSS training, but the index supplies only A and lacks a direct signed linkage.",
        "Obtain the signed full name, school record and attachment order; keep the candidate explicitly qualified.",("cambridge","memoir","first","pridi")),
    (337,34): Case("Chok Naranong",(0,0,0),"high_confidence",TEMPORAL,
        "The rare full name agrees with Chok Na Ranong when spacing is normalized. Both Pridi Institute and Manager Online identify the same person at the U.S. Free Thai founding discussion, and the institute places the discussion in the organizing period before OSS training.",
        "Confirm Harvard enrollment dates and the first dated individual OSS attachment. Do not infer a paid position or a degree.",("pridi","thai-history")),
    (337,35): Case("Ralph J Nardella",(1,0,2),"ambiguous",IDENTITY,
        "One literal Army candidate agrees on J, but the exact protected comparison has no hit. The indexed sergeant is not established from civilian namesakes.",
        "Verify the signed middle name and reference with a dated posting and civilian work forms.",("hq",)),
    (337,40): Case("Gilbert R Nary",(1,0,0),"ambiguous",IDENTITY,
        "One Army record agrees on the name and initial, but this unranked filing supplies no protected field or other identifying bridge.",
        "Request signed full name and first appointment or unit, then locate preceding work."),
    (337,42): Case("Charles P Nash",(1,0,55),"ambiguous",IDENTITY,
        "The original says Capt, with a short field outside the enlisted comparison. One Army name band record agrees on P; no checked commission or register reference establishes the captain's earlier history.",
        "Use signed middle name and service/commission orders to identify the branch and predecessor.",("register","hq")),
    (337,43): Case("Herman T Nash",(1,6,5),"ambiguous",IDENTITY,
        "The comparison-only padded field has no Army hit. One literal record agrees on T and six omit the initial; there is no evidence joining one to the lieutenant.",
        "Request signed commission, predecessor service and earlier employment history.",("register","hq")),
    (337,44): Case("John Nash",(112,0,0),"ambiguous",IDENTITY,
        "The Colonel filing has no middle initial and a short protected field outside the enlisted comparison. The 112 Army literal names do not establish identity. Sgt John S. Nash is a distinct indexed filing.",
        "Check signed full name, branch, commission and predecessor post without assigning the adjacent sergeant.",("register","hq")),
    (337,46): Case("Warren E Nash",(0,0,5),"unresolved",ARCHIVE,
        "The exact field has no match and all five literal Army name-band entries differ on middle initial. The names do not identify a specific predecessor.",
        "Find the signed middle name, original service reference, early posting and civilian work.",("hq",)),
    (338,1): Case("John Nasht",(0,0,0),"unresolved",ARCHIVE,
        "The render gives Nasht and Pvt. Literal Army and exact protected checks did not match. Postwar similarly named activity does not establish this wartime identity or an earlier job.",
        "Verify signed name, original field and earliest posting or civilian employer.",("hq",)),
    (338,2): Case("Albert Nasi",(0,0,0),"ambiguous",IDENTITY,
        "Rollins documents musician Albert Phillip Nassi and wartime Air Corps service. His exact initialized variant's Reserve Corps card has a substantially different protected field from the indexed Nasi. His school history cannot be assigned to this profile.",
        "Use the signed surname, middle name and protected field to confirm the indexed technician's identity and preceding affiliation.",("rollins","hq")),
    (338,5): Case("Angeline R Nastri",(0,0,0),"unresolved",ARCHIVE,
        "The original reads Angeline R and Caf-3. Exact and alternate spellings provide no independent wartime workplace or original-authority link.",
        "Get signed full name and original appointment and predecessor work. Do not connect Orlando solely by surname."),
}

# Name, name band, entry date code, civilian field, checked image, label and layout.
CARDS = {
    (337,29): ("Edward J Napieralski",(1,0,2),"121242","999",None,None,"enlistment"),
    (337,30): ("John B Napoles",(1,0,0),"250941","721",174,"Miner or mining-machine operator","enlistment"),
    (337,32): ("Ralph R Napolitano",(1,0,13),"140542","002",170,"Actor","enlisted_reserve_corps"),
    (337,36): ("Dino Nardi",(1,0,0),"240443","180",171,"Salesperson to consumers","enlistment"),
    (337,37): ("Joseph J Nardi",(2,0,6),"180542","221",172,"Bartender","enlistment"),
    (337,38): ("Warren L Nardin",(1,0,0),"140644","044",171,"Commercial artist","enlistment"),
    (337,39): ("Boleslaus V Narewski",(1,0,0),"050542","758",174,"Meat cutter, outside slaughtering and packing houses","enlistment"),
    (337,45): ("John S Nash",(3,10,99),"300942","056",171,"Photographer","enlistment"),
    (338,4): ("Thomas N Nassoor",(1,0,0),"200343","019",170,"Mechanical engineer","enlistment"),
    (338,6): ("Orlando P Nastri",(1,0,0),"090742","261",172,"Guard or watchman, except crossing watchman","enlistment"),
}
EARLY = {(337,30),(337,32),(337,37),(337,39)}
PADDED = {(337,43)}
UNMATCHED = {(337,35),(337,46),(338,1),(338,2)}
INITIAL_ONLY = (337,33)


def validate_baseline(db,archive):
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the 21 original one-log Box 551 dispositions.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,337,338,True,True)["rows"]
            if (r["page"],r["row"]) in selected}
    if fields.keys()!=CARDS.keys()|PADDED|UNMATCHED:
        raise ValueError("Recheck Army comparison eligibility.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[k][2:4],CARDS[k][-1])] if k in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected comparison at {k}.")
    names=[]
    for p,r,l,f,m,loc,serial in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,serial_number_normalized FROM source_records WHERE box_number=?""",(BOX,)):
        k=p,r
        if k not in selected:
            continue
        if loc!="230/86/37/04" or (k in {(337,42),(337,44)} and len(serial or "")!=4):
            raise ValueError(f"Recheck printed location or short field at {k}.")
        names.append((k,l,f,m))
    target,=db.execute("SELECT serial_number_normalized FROM source_records WHERE source_page=338 AND source_row_number=2").fetchone()
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
        if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected-{INITIAL_ONLY}:
            raise ValueError("Recheck pinned corpus, prefix eligibility or initial-only exclusion.")
        f.seek(0)
        nassi=[(card[41:47],card[79:80],sum(a!=b for a,b in zip(card[:8],target.encode())))
               for card in f if card[8:32].strip()==b"NASSI ALBERT P"]
        if nassi!=[(b"230542",b"3",7)]:
            raise ValueError("Recheck the differently spelled Rollins/Reserve Corps candidate.")
    for k,c in bands.items():
        expected=CARDS[k][1] if k in CARDS else CASES[k].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal Army-name band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1290-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,29 if page==337 else 1,BOX),locator=f"Printed p. {page}, selected Box 551 cells"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; ten exact name and protected-reference matches"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; enlistment and Enlisted Reserve Corps layouts and civilian field"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"COI July 1941; formal OSS creation June 13, 1942",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; rank and surname ranges, not individual jacket inspection",A),
    ]
    orgs=[]
    if page==337:
        docs.extend([
            source(p+"pridi",PRIDI,"The Free Thai Movement: A Great Mission",None,"Pridi Banomyong Institute","2022-08",
                   "Free Thai in the United States; planning December 1941–May 1942; English and Thai versions",B),
            source(p+"thai-history",THAI_HISTORY,"Free Thai: historical retrospective","Rom Bunnag","Manager Online","2016-04-01",
                   "U.S. organizing meeting; identifies Chok Na Ranong as a Thai student from Harvard University",C),
            source(p+"cambridge",CAMBRIDGE,"Thailand's Secret War: Index","E. Bruce Reynolds","Cambridge University Press",
                   "2005","PDF image 1; scholarly cross-reference Anon na Phomphet and Anonda na Pombejara, not proof of index identity",C),
            source(p+"first",PRIDI_FIRST,"Phon Intharathat and the U.S. Free Thai movement",None,"Pridi Banomyong Institute","2025-02",
                   "Identifies Anon na Phomphet in the first American Free Thai group; group OSS training context",B),
            source(p+"memoir",MEMOIR,"My Life in Wartime and Peace","Phoonsuk Banomyong","Pridi Banomyong Institute","2021-12",
                   "Republished memoir: Anon was studying in the United States when war began and then entered Free Thai; school unnamed",B),
            source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
                   "Government Printing Office (Internet Archive scan)","1945","Searchable text; no concordant service and surname reference for the three officers",A),
            source(p+"polish",POLISH,"Polish historical compilation: Americans of Polish background in OSS",None,
                   "Institute of National Remembrance (Poland)",None,
                   "Physical image 108; lists Boleslaus V. Narewski with OSS in Yugoslavia; no earlier unit or transfer date",C),
        ])
        orgs=[existing_org(db,p+"army-org",ARMY_ID),existing_org(db,p+"harvard",HARVARD_ID),
              dict(key=p+"free-thai",canonical_name="Free Thai Movement",historical_name="Seri Thai",
                   aliases=["Free Thai","Seri Thai Movement","เสรีไทย"],organization_type="wartime resistance movement",
                   sector="labor_nonprofit_and_religion",country="Thailand",
                   normalization_notes="The U.S. organizing group was one part of the movement. A civilian organizing role does not make the organization an employer.")]
    else:
        docs.append(source(p+"rollins",ROLLINS,"In Remembrance: Gold Stars of Rollins During the Armed Conflicts of the Twentieth Century",
                           None,"Rollins College Archives","2023-05-11","Albert Phillip Nassi profile; not linked to indexed Albert Nasi",B))
    for img in sorted({card[4] for k,card in CARDS.items() if k[0]==page and card[4]}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; checked historical occupation label"))
    cases={}
    for (pg,r),c in CASES.items():
        if pg!=page:
            continue
        roles=[]
        variants=None
        if (pg,r)==(337,33):
            roles=[result(None,None,"Student in the United States (candidate identity)","student","medium",B,
                       "At the start of the Pacific war, as recalled in a memoir","documented_prewar",
                       "Phoonsuk Banomyong recalls that Anon na Phomphet was studying in the United States when war began and later joined Free Thai.",
                       "The memoir does not name a school. Independent research supports this candidate's wartime pathway, but initial A and surname do not establish the original index identity.",
                       ("memoir",),("cambridge","first","pridi","timeline"),location=(None,None,"United States"))]
        if (pg,r)==(337,34):
            variants=["Chok Na Ranong","จก ณ ระนอง"]
            roles=[
                result("free-thai","Seri Thai (Free Thai)","Civilian organizing participant","volunteer","high",B,
                       "U.S. organizing phase, December 1941 to May 1942; exact meeting date unconfirmed","documented_prewar",
                       "During the early organizing period in the United States, Chok Na Ranong proposed the name Seri Thai at a meeting of Thai students and officials.",
                       "The account places the organizing phase before formal OSS creation. It does not establish his individual training or assignment date, paid work, or a direct transfer.",
                       ("pridi","thai-history"),("timeline",),location=("Washington", "District of Columbia","United States")),
                result("harvard","Harvard University","Student","student","medium",C,
                       "Reported at the U.S. Free Thai organizing meeting, early 1942","documented_prewar",
                       "A Thai retrospective identifies Chok Na Ranong as a Harvard University student at the U.S. Free Thai organizing discussion.",
                       "Enrollment dates, program, and degree were not verified from Harvard records. Student status is not employment.",
                       ("thai-history",),("pridi","timeline"),location=("Cambridge","Massachusetts","United States")),
            ]
        cases[r]=(c.name,BOX,OLD,1,c.identity,c.status,variants,c.assessment,
                  f"Box {BOX}: {c.follow}",("army",*c.refs),roles)
    for k,(name,_,entry,code,img,label,layout) in CARDS.items():
        pg,r=k
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        early=k in EARLY
        reserve=layout=="enlisted_reserve_corps"
        card="Enlisted Reserve Corps card" if reserve else "Army enlistment card"
        note=f"The nonshared protected field and name match the {day} {card}."
        follow="Find the named earlier employer and confirm the first dated OSS assignment or preceding unit."
        ctx=["army","tech","timeline"]
        roles=[]
        if early:
            role="Enlisted Reserve Corps entry" if reserve else "Army enlistment"
            timing=("The Army reserve record predates formal OSS creation but not COI. The date is not active-duty induction or an OSS accession."
                    if reserve else "The Army entry predates formal OSS creation but not COI. No direct OSS handoff or final predecessor unit is established.")
            roles.append(result("army-org","Enlisted Reserve Corps" if reserve else "United States Army",role,"military_assignment","high",A,
                f"Recorded {day}","documented_prewar",f"The matched {card} records {name}'s {role.lower()} on {day}.",
                timing,("army",),("tech","timeline"),start=day))
        if k==(337,39):
            note+=" A separate historical roster names the exact initialized name in OSS service in Yugoslavia, but does not date first OSS assignment or name a civilian workplace."
            ctx.append("polish")
        if label:
            timing=("The category was recorded before formal OSS creation, not a workplace, range of work dates, or direct predecessor."
                    if early else "The date is after formal OSS creation. The category cannot be placed relative to the individual's first OSS posting.")
            if reserve:
                timing+=" The reserve card does not establish the active-duty date."
            roles.append(result(None,None,f"{label} (Army civilian category)","unknown","medium",A,
                f"Recorded {day}","documented_prewar" if early else "temporal_relation_uncertain",
                f"The matched {card} records civilian category {code} for {name}: {label.lower()}.",
                timing,("army",f"code-{img}"),("tech","timeline")))
            ctx.append(f"code-{img}")
        else:
            note+=" Civilian code 999 remains uninterpreted and does not establish unemployment."
        if reserve:
            follow="Find the dated reserve-to-active orders and a named theater, troupe, studio, or other earlier workplace."
        status=TEMPORAL if early else OCCUPATION if label else ARCHIVE
        cases[r]=(name,BOX,OLD,1,"high_confidence",status,None,note,f"Box {BOX}: {follow}",tuple(ctx),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 551 documentary recheck")
    for item in out["sources"]:
        item["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        band=CARDS[k][1] if k in CARDS else CASES[k].counts
        context=("Initial-only given name; excluded from the literal Army prefix audit." if k==INITIAL_ONLY else
                 f"Army literal name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial; records, not people.")
        a.update(query_text=f"{cases[r][0]}: printed filing, eligible Army comparisons, exact and variant wartime/earlier occupational or official searches.",
                 query_variant_type="single_log_disposition_manual_revisit",research_notes=context,rejection_reasons=cases[r][7])
    for u in out["person_updates"]:
        old,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if old in {"high","critical"}:
            u["archival_review_priority"]=old
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    left,right=(page_bundle(db,n,started,completed) for n in (337,338))
    left["bundle_version"]="b1290-box551-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        left[key].extend(right[key])
    return left


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
