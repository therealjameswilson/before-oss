"""Recheck Box 559 and document a qualified War Labor Board assignment."""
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
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
OUT = ROOT / f"research/evidence-box559-recheck_batch-1295_{DATE}.json"
C = "C_reputable_contemporary_or_scholarly"
BOX = 559
ESTELLE, PAUL, RICHARD, ELIZABETH, OSGOOD = (341,44),(342,3),(342,4),(342,13),(342,16)
NWLB_ID = "a8ce93c2-f4e3-51c8-9793-253e96cc7160"
OEM = "https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f/pdf/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f.pdf#page=43"
OWI = "https://www.govinfo.gov/content/pkg/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e/pdf/GOVPUB-PR32_5000-47d7523761143ec5bc07fd1f5918ae2e.pdf#page=10"
SMOKEJUMPER = "https://www.legacy.com/us/obituaries/name/paul-nicholas-obituary?pid=194108595"
ROSENBLATT = "https://www.loc.gov/item/afc2001001.53752/"
DEED = "https://rerecord.library.columbia.edu/pdf_files/ldpd_7031148_022_16.pdf#page=33"

CASES = {
    ESTELLE: Case("Estelle K Nichnowiitz",(0,0,0),"unresolved",ARCHIVE,
        "The printed name reads Nichnowiitz and the grade is Caf-4. An Estelle K. Nichnowitz cemetery lead differs in spelling and supplies no independent wartime or workplace linkage. The variant is for discovery, not a correction.",
        "Check the signed surname, middle name, original appointment and earlier work."),
    (342,1): Case("Edna B Nicholas",(0,0,0),"unresolved",ARCHIVE,
        "The unranked row supplies no protected reference. A similarly named historical civilian identity is a discovery lead only; it does not provide the indexed appointment or an earlier employer.",
        "Request the signed name, any contemporaneous alternate surname and the first dated appointment."),
    (342,5): Case("Robert C Nicholas",(2,0,27),"ambiguous",IDENTITY,
        "Two literal Army candidates agree on C. The unranked row's four-digit field is not eligible for an enlisted search and is not the same field as the adjacent Robert Nicholas filing. No role is assigned from name alone.",
        "Reinspect the original four-digit field and signed name; establish a dated appointment before assigning either military namesake.",("register",)),
    (342,6): Case("Robert Nicholas",(29,0,0),"ambiguous",IDENTITY,
        "Twenty-nine literal Army name-band entries do not select the indexed captain. The six-digit field is outside the enlisted comparison. Robert Nicholas Young has a different surname and is not a match; the adjacent Robert C. Nicholas remains separate.",
        "Verify commission, branch, signed middle name and earliest dated assignment or civilian work.",("register","hq")),
    (342,10): Case("Ann R Nichols",(0,0,1),"unresolved",ARCHIVE,
        "The one literal Army entry differs on the middle initial. P-2 is a grade, not a named workplace, and exact-name results outside the wartime period do not establish her earlier work.",
        "Request signed middle name, original appointment and dated employment history."),
    (342,12): Case("Delia F Nichols",(0,0,0),"unresolved",ARCHIVE,
        "An 1898 real-estate record names a Delia F. Nichols. Nothing establishes continuity with the unranked wartime filing or provides a credible employer.",
        "Request signed name, prior names if recorded, and original appointment with predecessor work.",("deed",)),
    ELIZABETH: Case("Elizabeth G Nichols",(0,0,0),"unresolved",ARCHIVE,
        "The printed Caf-4 row includes the exact note also AS. Its expansion and any cross-reference are not established. Later Elizabeth Nichols results do not link to the initialized wartime filing.",
        "Check the signed name and original routing note before interpreting AS; then seek the prior workplace."),
    (342,14): Case("Frank B Nichols",(5,7,43),"ambiguous",IDENTITY,
        "Five literal Army entries agree on B and seven have no middle initial. The unranked and unnumbered row has no common-name bridge to a wartime service or civilian employer.",
        "Request signed full name, original appointment and dated work or service."),
    (342,17): Case("Raymond A Nichols",(5,6,51),"ambiguous",IDENTITY,
        "Five literal Army candidates agree on A and six lack it. The major's six-digit field is outside the enlisted lookup; the searchable 1945 register had no concordant surname and field.",
        "Verify signed commission, branch, service reference and predecessor unit or civilian work.",("register","hq")),
    (342,18): Case("Richard L Nichols",(7,3,50),"ambiguous",IDENTITY,
        "Seven Army names agree on L, three omit it. The unranked filing provides no protected reference or wartime corroborator. Do not identify this person with the separately indexed Richard Nicholas.",
        "Request signed name and earliest appointment or posting, then confirm preceding work."),
    (342,19): Case("Robert B Nichols",(10,11,224),"ambiguous",IDENTITY,
        "Ten literal Army names agree on B; eleven omit a middle initial. The captain's six-digit field is outside the enlisted lookup, and the searchable 1945 register did not corroborate it.",
        "Get the signed middle name, service and commission or other identifier; do not adopt a burial-list namesake's work.",("register","hq")),
}
CARDS = {
    PAUL: ("Paul B Nicholas",(1,5,11),"291042","698",174,"Radio and phonograph manufacturing"),
    RICHARD: ("Richard Nicholas",(13,0,0),"150141","781",175,"Motor vehicle mechanic or repairer"),
    (342,11): ("Calvin J Nichols",(2,1,8),"200144","097",171,"Manager or official, not elsewhere classified"),
}


def validate_baseline(db,archive):
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the 14 one-log Box 559 dispositions.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,341,342,True,True)["rows"]
            if (r["page"],r["row"]) in selected}
    if fields.keys()!=CARDS.keys():
        raise ValueError("Recheck field width and match eligibility.")
    for k,f in fields.items():
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        if f["shared_identifier"] or f["comparison_basis"]!="exact_eight_digit" or hits!=[("name_agrees",*CARDS[k][2:4],"enlistment")]:
            raise ValueError(f"Recheck protected comparison at {k}.")
    names=[]
    widths={(342,5):4,(342,6):6,(342,17):6,(342,19):6}
    for pg,r,l,f,m,loc,note,serial in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,notes_raw,serial_number_normalized FROM source_records WHERE box_number=?""",(BOX,)):
        k=pg,r
        if k not in selected:
            continue
        if loc!="230/86/37/05" or (k==ELIZABETH and note!="also AS") or (k in widths and len(serial or "")!=widths[k]):
            raise ValueError(f"Recheck printed note, location or field width at {k}.")
        names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected:
        raise ValueError("Recheck pinned corpus and name-band eligibility.")
    for k,c in bands.items():
        expected=CASES[k].counts if k in CASES else CARDS[k][1]
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal name band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1295-p{page}-"
    idx,army,tech,codes=official()
    docs=[dict(index_doc(idx,p,page,44 if page==341 else 1,BOX),locator=f"Printed p. {page}; manually checked Box 559 filings"),
          dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; literal name-band review")]
    orgs=[]
    if page==342:
        docs.extend([
            dict(tech,key=p+"tech",locator="PDF images 44–46; enlistment dates and civilian occupation field"),
            source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
                   None,"COI July 1941 and formal OSS creation June 13, 1942",A),
            source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
                   "National Archives and Records Administration",None,"Box 100; rank and surname ranges only",A),
            source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
                   "Government Printing Office (Internet Archive scan)","1945","Searchable text; no concordant surname and protected field for the checked officers",A),
            source(p+"deed",DEED,"The Record and Guide, October 15, 1898",None,"Columbia University Libraries digital copy",
                   "1898-10-15","PDF image 33; namesake Delia F. Nichols, no wartime identity link",C),
            source(p+"smokejumper",SMOKEJUMPER,"Paul Anthony Nicholas obituary",None,"Newcomer Cremations (Legacy reproduction)",
                   "2019","Wartime entry of a smokejumper named Paul Anthony Nicholas, not Paul B. Nicholas",C),
            dict(source(p+"rosenblatt",ROSENBLATT,"Robert Jefferson Rosenblatt Collection",None,"Library of Congress, Veterans History Project",
                        "2007","Service summary relates to Rosenblatt; Richard Nicholas is separately listed under Names",A),
                 archival_identifier="AFC/2001/001/53752"),
            source(p+"oem",OEM,"OEM Handbook: Functions and Administration","Office for Emergency Management",
                   "U.S. Government Publishing Office digital copy","1942-05","Foreword dates the edition. PDF image 43 lists Osgood Nichols as public-information contact for War Labor Board disputes.",A),
            source(p+"owi",OWI,"Handbook of Emergency War Agencies","Office of War Information",
                   "U.S. Government Publishing Office digital copy","1943-03","PDF image 10, National War Labor Board Division of Public Information; no mid-initial or individual OSS accession date",A),
        ])
        orgs=[existing_org(db,p+"army-org",ARMY_ID),existing_org(db,p+"nwlb",NWLB_ID)]
    for img in sorted({card[4] for k,card in CARDS.items() if k[0]==page}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}, visually checked historical category"))
    cases={r:(c.name,BOX,OLD,2,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for (pg,r),c in CASES.items() if pg==page}
    for k,(name,_,entry,code,img,label) in CARDS.items():
        pg,r=k
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        early=k==RICHARD
        match=f"The indexed name and nonshared protected field agree with the {day} Army enlistment card."
        before=("The category is recorded before both COI and OSS, but the card names no repair shop, employer or work dates."
                if early else "The card postdates formal OSS creation. It names no employer and does not date the work relative to the individual's first OSS assignment.")
        roles=[result(None,None,f"{label} (Army civilian category)","unknown","medium",A,f"Recorded {day}",
                      "documented_prewar" if early else "temporal_relation_uncertain",
                      f"The matched card records civilian category {code}: {label.lower()}.",before,("army",f"code-{img}"),("tech","timeline"))]
        context=["army","tech","timeline",f"code-{img}"]
        if early:
            context.append("rosenblatt")
            roles.append(result("army-org","United States Army","Army enlistment","military_assignment","high",A,
                                f"Recorded {day}","documented_prewar",
                                "The matched Army card records Richard Nicholas enlisting on January 15, 1941.",
                                "This entry predates COI and OSS; it does not name a predecessor unit or prove a direct transfer.",
                                ("army",),("tech","timeline"),start=day))
        if k==PAUL:
            context.append("smokejumper")
        cases[r]=(name,BOX,OLD,2,"high_confidence",TEMPORAL if early else OCCUPATION,None,match,
                  f"Box {BOX}: Request dated first OSS orders, preceding Army unit if documented, and named civilian workplace.",
                  tuple(context),roles)
    if page==342:
        match=("The unusual name, civilian grade and consistent federal information-management roles support Osgood Nichols as a probable match to "
               "the Box 559 filing. Neither War Labor Board edition prints M or independently links him to the indexed OSS appointment.")
        roles=[result("nwlb","War Labor Board","Public-information contact on labor disputes","government_assignment","medium",A,
                      "Listed May 1942; director title documented separately in March 1943","documented_prewar",
                      "The May 1942 Office for Emergency Management handbook names Osgood Nichols as the War Labor Board contact for information on labor-management disputes.",
                      "The listing predates formal OSS creation. The March 1943 handbook identifies him as Director of Public Information then; it does not date his promotion or establish the immediate predecessor to OSS.",
                      ("oem",),("owi","timeline"),location=("Washington","District of Columbia","United States"))]
        cases[16]=("Osgood M Nichols",BOX,"completed",3,"probable","completed",None,match,
                   "Box 559: Confirm signed middle name and the date and terms of the transition from federal public-information work to OSS.",
                   ("oem","owi"),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 559 documentary recheck")
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        if k==OSGOOD:
            a.update(query_text="Osgood M Nichols: May 1942 and March 1943 federal handbooks, War Labor Board name and role.",
                     query_variant_type="dated_federal_staff_directories",
                     rejection_reasons="The March 1943 director title is not moved back to May 1942. No signed identity, start date or direct transition into OSS.")
            continue
        band=CARDS[k][1] if k in CARDS else CASES[k].counts
        rejection={PAUL:"The 1942 smokejumper and mechanic candidate has documented middle name Anthony, not B.",
                   RICHARD:"The Library of Congress collection names Nicholas as a contributor; the military biography is Rosenblatt's."}
        a.update(query_text=f"{cases[r][0]}: printed filing, exact and variant service and earlier occupation searches, Army literal and eligible protected checks.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial; records, not people.",
                 rejection_reasons=rejection.get(k,cases[r][7]))
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    out,right=(page_bundle(db,page,started,completed) for page in (341,342))
    out["bundle_version"]="b1295-box559-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        out[key].extend(right[key])
    for doc in out["sources"]:
        doc["access_date"]=DATE
    for u in out["person_updates"]:
        old,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if old in {"high","critical"}:
            u["archival_review_priority"]=old
    return out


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
