"""Review the nineteen single-log negative dispositions in Box 527."""
import argparse
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc

DATE = "2026-12-01"  # Local date of research in New York.
BOX = 527
OUT = ROOT / f"research/evidence-box527-recheck_batch-1276_{DATE}.json"
OLD = "no_reliable_result_after_protocol"
ARCHIVE = "requires_archival_review"
IDENTITY = "needs_identity_review"
OCCUPATION = "occupation_only_found"
TEMPORAL = "needs_temporal_review"
HQ = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/personnel-folder-list.pdf#page=3"
THESIS = "https://iris.unica.it/retrieve/handle/11584/256018/318571/Tesi%20di%20dottorato-%20Brendan%20Connors.pdf#page=105"
YALE = "https://www.cga.ct.gov/hco/books/Obituary_Record_of_Grads_Yale_1946-47.pdf#page=135"
JOOS = "https://languagelog.ldc.upenn.edu/myl/JoosImprovisingReconverting.pdf#page=36"


@dataclass(frozen=True)
class Case:
    name: str
    counts: tuple[int,int,int]  # agreeing or no initial required / absent / different
    identity: str
    status: str
    assessment: str
    follow: str
    refs: tuple[str,...] = ()


CASES = {
    (322,32): Case("Susan C Millett",(0,0,0),"unresolved",ARCHIVE,
        "The cited 1945 newspaper lead for an attorney was not inspectable as a source linking the attorney to this jacket. A 1948 Cranford pupil named Susan Millett is a different generation, not a prior legal role for this civilian.",
        "Obtain the full 1945 newspaper item and signed OSS hiring papers; check a dated New York bar register only once the applicant's full name and chronology are known.",("cranford",)),
    (322,35): Case("John C Milligan",(2,6,41),"ambiguous",IDENTITY,
        "Two Army candidates agree on C, six lack an initial and 41 differ. The civilian index grade is not identifying evidence for any Army candidate or related industrial or directory reference.",
        "Compare full middle name, wartime employing office and dated locality from the signed papers with both exact-initial candidates."),
    (322,36): Case("Lloyd S Milligan",(0,0,3),"unresolved",ARCHIVE,
        "The render confirms 1st Lt and S. All three exact surname/given-name Army returns have different initials; the enlistment file also does not enumerate commissioned officers.",
        "Request signed commission and first posting; if Army, look in HQ officer roll 19, not at namesakes with a conflicting initial.",("hq",)),
    (322,37): Case("Vincent Milligan",(1,0,0),"ambiguous",IDENTITY,
        "The index reads USNR, not an officer grade. The single Army name band and a 1948 Oregon newspaper namesake do not establish a Naval Reserve identity, branch change or earlier occupation.",
        "Request full name, naval grade and service dates. If commissioned naval service is confirmed, compare HQ naval officer roll 23; do not convert USNR to a rank.",("oregon","hq")),
    (322,38): Case("Wayne A Milligan",(1,0,0),"probable",IDENTITY,
        "A seven-digit field produces one same-name Army entry only after machine padding. Its December 20, 1945 date is after OSS dissolution; it is neither an exact identity match nor evidence of earlier occupation.",
        "Compare the full signed reference, rank and posting in Box 527. If the Army link is corroborated, compare HQ roll 9 and do not use the December 1945 card for pre-OSS work.",("army-detail","hq","timeline")),
    (322,39): Case("Anne Milliken",(0,0,0),"high_confidence",TEMPORAL,
        "Connors identifies the distinctive name in OSS Rome. The Yale institutional record, using her later Franchetti identity, lists Bryn Mawr in 1937–38; the Linguistic Society's 1942 member listing, reproduced by Joos, puts the same distinctive name in Navy Department civil service. Her first OSS appointment is not dated; a family company is not her employer on this evidence.",
        "Request the civilian application, Navy personnel action and first OSS appointment; compare the full truncated index note. Establish the end of Navy work and whether there was an intervening role.",("connors","yale","joos","mhs")),
    (322,40): Case("Gerrish H Milliken",(1,0,1),"ambiguous",IDENTITY,
        "Yale records the elder Gerrish Hill Milliken's Deering, Milliken & Company career and the identically named 1940-class junior. A September 1941 defense bulletin lists a Gerrish Milliken with the firm on a cotton-industry committee but gives no suffix or OSS bridge.",
        "Compare dates, suffix and signed civilian hiring materials. Use the cotton-industry committee list and company career only after deciding whether this filing belongs to the elder, junior, or neither.",("yale","cotton")),
    (322,42): Case("Spiro H Millios",(1,0,0),"high_confidence",OCCUPATION,
        "An exact nonshared protected-field and name match identifies the May 17, 1943 Army entry. Code 1-70 is the civilian sales-clerk category. A District of Columbia landmark report mentions a Spiro Millios in restaurant ownership in 1959; that is not a wartime sales employer.",
        "Look for the named employer in the original application, then compare the eligible source with wartime directories. If useful for chronology, check HQ enlisted roll 9.",("army-detail","sales","landmark","hq")),
    (322,43): Case("Charles H.C. Mills",(12,2,135),"ambiguous",IDENTITY,
        "The two punctuated initials and Capt are visible. The Army name band tests only the first initial, not C; twelve H candidates cannot identify the officer. The zero-padding comparison gives no hit.",
        "Obtain both expanded middle names, branch and initial assignment. Search HQ roll 19 for Army or naval officer roll 23 only if the branch matches.",("hq",)),
    (322,44): Case("Donald A Mills",(2,2,54),"ambiguous",IDENTITY,
        "The exact eligible Army field returns no hit. Two name-band entries agree on A, but no dated posting or independent indicator identifies either as the indexed private.",
        "Verify the signed reference and unit; order the appropriate Army HQ enlisted roll 9 only if the branch is confirmed.",("hq",)),
    (322,46): Case("Henry E Mills",(2,9,34),"ambiguous",IDENTITY,
        "Two Army names agree on E and nine omit the initial. With no printed grade or identifier for this row, none shows a corroborated dated role.",
        "Request the signed name, birth year if required for disambiguation, wartime employer, assignment and actual personnel category."),
    (323,1): Case("Hiram J Mills",(1,0,0),"high_confidence",OCCUPATION,
        "The December 3, 1942 Army entry agrees exactly on nonshared protected field and full indexed name. The amended Army manual maps the category to students. That is not a named school, term, qualification or employer.",
        "Request signed education and civilian work before Army entry and date of earliest OSS appointment. Compare HQ enlisted roll 9 if the service chronology remains open.",("army-detail","student","hq","timeline")),
    (323,2): Case("Myrtle B Mills",(0,0,0),"unresolved",ARCHIVE,
        "The grade is printed Caf-5. It supplies an OSS classification clue but no earlier employing agency or occupation. Exact-name directories did not connect a dated civilian role to this filing.",
        "Check classified civil-service forms, full middle name and prior federal or private-sector appointments; preserve Caf-5 as printed."),
    (323,3): Case("Mary M Millspaugh",(0,0,0),"unresolved",ARCHIVE,
        "Name and M were visibly confirmed. The Ithaca 1942 directory lead lists a different given name under Millspaugh, and further Mary and middle-initial searches did not identify a dated role with an OSS bridge.",
        "Request original signed and alternate names and employment chronology. Do not attach work from another Millspaugh or a family member.",("ithaca",)),
    (323,4): Case("Ian I Milne",(0,0,0),"unresolved",ARCHIVE,
        "The index shows LtCol, with I as the separate middle initial. Gazette and Allied variants did not give corroborating full name and unit; neither a surname nor the abbreviation establishes nationality.",
        "Confirm full names and branch, then seek Army HQ roll 19 or the appropriate Allied service register if the signed appointment supports it.",("hq",)),
    (323,7): Case("Billy G Milton",(1,1,2),"ambiguous",IDENTITY,
        "One Army name-band record agrees on G, but the comparison-only padded field is empty. First-lieutenant rank and Billy or William variants do not supply a second identifier.",
        "Verify printed forename, middle name, branch and first assignment; use HQ roll 19 for an Army officer only after branch verification.",("hq",)),
    (323,8): Case("Jules Milton",(1,0,0),"ambiguous",IDENTITY,
        "One literal Army candidate lacks an index reference against which to check it. The original gives no branch or initial, and exact-name civilian searches did not link a prior job to the jacket.",
        "Look for signed forename and a service reference or first recruiting location, then test the Army candidate and possible alternate spellings."),
    (323,9): Case("Russell S Milton",(0,0,1),"unresolved",ARCHIVE,
        "The exact eight-digit check returns no Army hit; the sole literal Army name-band record has a different initial. Neither Sgt nor a surname-only return establishes the branch or earlier employer.",
        "Verify full middle name, original protected field and service. If Army, look in HQ enlisted roll 9; do not attach the conflicting initial.",("hq",)),
    (323,10): Case("Stavos J Milton",(0,0,0),"unresolved",ARCHIVE,
        "The rendered given name is Stavos, not Stavros. Searching that latter form and the captain variants did not connect a dated earlier unit or civilian position.",
        "Request signed full given name, branch and first appointment. Search HQ officer roll 19 or naval officer roll 23 only with service support; never infer nationality from a possible spelling.",("hq",)),
}

EXPECTED_FIELDS = {
    (322,38): ("seven_digit_zero_padded_lead",("name_agrees","201245","008")),
    (322,42): ("exact_eight_digit",("name_agrees","170543","170")),
    (322,43): ("seven_digit_zero_padded_lead",None),
    (322,44): ("exact_eight_digit",None),
    (323,1): ("exact_eight_digit",("name_agrees","031242","992")),
    (323,7): ("seven_digit_zero_padded_lead",None),
    (323,9): ("exact_eight_digit",None),
}


def validate_baseline(db, archive):
    rows={(r["source_page"],r["source_row_number"]) for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
          if r["box_number"]==BOX}
    if rows!=CASES.keys():
        raise ValueError("The Box 527 selection changed.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,322,323,True)["rows"]
            if (r["page"],r["row"]) in CASES}
    if fields.keys()!=EXPECTED_FIELDS.keys():
        raise ValueError("Recheck eligible Box 527 fields.")
    for k,x in fields.items():
        basis,hit=EXPECTED_FIELDS[k]
        seen=tuple((m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"]) for m in x["matches"])
        if x["comparison_basis"]!=basis or x["shared_identifier"] or seen!=((hit,) if hit else ()):
            raise ValueError(f"Recheck Box 527 field comparison {k}.")
    names=[((p,r),s,f,m) for p,r,s,f,m in db.execute("""
        SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial
        FROM source_records WHERE box_number=?""",(BOX,)) if (p,r) in CASES]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as rows:
        counts,total,digest=count_candidate_prefixes(names,rows)
    if (total,digest)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army name-band input.")
    for k,c in CASES.items():
        stats=counts[k]
        if (stats["middle_agrees"]+stats["middle_not_required"],stats["middle_absent"],stats["middle_differs"])!=c.counts:
            raise ValueError(f"Recheck literal Army name band {k}.")


def existing_org(db, key, oid):
    row=db.execute("""SELECT canonical_name,historical_name,aliases_json,organization_type,sector,city,state_or_region,
                             country,parent_organization_id,successor_organization_id,active_dates,normalization_notes
                      FROM organizations WHERE organization_id=?""",(oid,))
    fields=[d[0] for d in row.description]
    values=dict(zip(fields,row.fetchone(),strict=True))
    values["aliases"]=json.loads(values.pop("aliases_json"))
    return dict(key=key,organization_id=oid,**values)


def page_bundle(db, page, started, completed):
    p=f"b1276-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,32 if page==322 else 1,BOX),locator=f"Printed p. {page}, Box 527 selected names and ranks visually checked"),
        dict(army,key=p+"army",locator="Pinned literal name-band comparison and eligible private fields; protected fields withheld"),
        dict(tech,key=p+"army-detail",locator="PDF images 44–46, date, name, and civilian occupation record fields"),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,
               "UD-WX1567, Box 100, Job M-112: roll 9 Army enlisted, roll 19 Army officer, roll 23 naval officer ranges; finding aid only",A),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",
               None,"National Archives and Records Administration",None,"OSS formed in June 1942 and dissolved fall 1945",A),
    ]
    college=result("bryn-mawr","Bryn Mawr","Student","student","high",B,
        "1937–38 academic period; no degree or precise term documented","documented_prewar",
        "Anne Milliken attended Bryn Mawr in 1937–38, according to Yale's 1946–47 graduate obituary record.",
        "Attendance predates OSS. The 1945 identification in Connors and the Yale obituary provide a distinctive name and compatible identity. No graduation, college job or degree is inferred.",
        ("yale",),("connors","mhs"),start="1937",end="1938",location=("Bryn Mawr","Pennsylvania","United States"))
    navy=result("navy","Navy Department Civil Service","Civil-service role; title not stated","employment","medium",B,
        "Roster dated 1942; start and end dates not established","temporal_relation_uncertain",
        "A 1942 Linguistic Society of America listing places an Anne Milliken in Navy Department civil service. It is a strong lead for this indexed civilian; the first OSS date is unverified.",
        "Joos reproduces the contemporary membership text. It records a wartime employer but no personnel action, title or transfer date. Placement before the first OSS assignment remains unproved.",
        ("joos",),("connors","yale"),field="named")
    sales=result(None,None,"Sales clerk (Army civilian category)","unknown","medium",A,
        "Civilian category recorded on May 17, 1943","temporal_relation_uncertain",
        "Spiro H. Millios's name-and-reference matched Army entry records a sales-clerk civilian category in May 1943.",
        "The Army classification is not a named employer, dated job tenure, or proof that his first OSS assignment began after the record. The 1959 restaurant reference cannot name his wartime employer.",
        ("army","sales"),("army-detail","landmark"))
    student=result(None,None,"Student (Army civilian category)","student","medium",A,
        "Civilian category recorded on December 3, 1942","temporal_relation_uncertain",
        "Hiram J. Mills's name-and-reference matched Army entry records student as his civilian category in December 1942.",
        "The amended Army codebook supports the category but gives no school, term or first OSS date. It is not a civilian employment claim.",
        ("army","student"),("army-detail","timeline"))
    finding={(322,39):[college,navy],(322,42):[sales],(323,1):[student]}
    if page==322:
        docs.extend([
            dict(codes,key=p+"sales",stable_url=codes["stable_url"]+"#page=171",
                 locator="PDF image 171, printed XI, 1-70 sales clerks; visually checked"),
            source(p+"connors",THESIS,"The U.S. Foreign Service in Italy and the Byington Family: Consular Dynasty in Naples (1897–1973)",
                   "Brendan Connors","Università degli Studi di Cagliari","2018","PDF image 105, note 378; Anne Milliken in wartime OSS Rome",C),
            source(p+"yale",YALE,"Obituary Record of Graduates of Yale University, 1946–1947",
                   "Yale University","Connecticut General Assembly digital library","1947",
                   "PDF image 135, Gerrish Hill Milliken entry: Anne attended Bryn Mawr 1937–38; also identifies the elder and junior namesakes",B),
            source(p+"joos",JOOS,"Notes on the Development of the Linguistic Society of America, V: Improvising, 1940–1945",
                   "Martin Joos","Language Log, University of Pennsylvania",None,
                   "PDF image 36, printed p. 137; reproduces Language vol. 18 (1942), pp. 306–307, Anne Milliken Navy Department Civil Service",B),
            source(p+"mhs","https://mainehistoricalsociety.libraryhost.com/repositories/2/archival_objects/23808",
                   "Franchetti correspondence, 1990–2000",None,"Maine Historical Society",None,
                   "Coll. 4180, Box 125, Folder 13; catalog entry for Anne Milliken Franchetti, later name only",B),
            source(p+"cotton","https://fraser.stlouisfed.org/files/docs/publications/oem/victory/victory_19410909.pdf#page=14",
                   "Defense, September 9, 1941","Office for Emergency Management","FRASER, Federal Reserve Bank of St. Louis","1941-09-09",
                   "Image 14, cotton grey goods committee membership, lists Gerrish Milliken with Deering Milliken & Co.; not the OSS filing",A),
            source(p+"landmark","https://planning.dc.gov/sites/default/files/dc/sites/op/publication/attachments/Lunch%20Room%20and%20Shed%20Landmark%20Application%2007%2030%202015_0.pdf#page=22",
                   "Lunch Room and Shed landmark application",None,"District of Columbia Office of Planning","2015",
                   "Physical PDF image 22, Cadillac Restaurant, Spiro Millios named in a 1959 context only",A),
            source(p+"cranford","https://www.digifind-it.com/cranford/data/newspapers/chronicle/1948/1948-03-18.pdf#page=6",
                   "Cranford Citizen and Chronicle, March 18, 1948",None,"Cranford Citizen and Chronicle","1948-03-18",
                   "Image 6, classroom activities; Susan Millett is a school pupil, namesake screen only",C),
            source(p+"oregon","https://oregonnews.uoregon.edu/lccn/sn85042470/1948-06-03/ed-1/seq-8/",
                   "The Statesman, June 3, 1948",None,"University of Oregon Libraries, Historic Oregon Newspapers","1948-06-03",
                   "Page 8, Vincent Milligan in a postwar announcement with no military bridge",C),
        ])
        orgs=[existing_org(db,p+"bryn-mawr","242079a5-4289-5105-83e6-51898d6cb032"),
              existing_org(db,p+"navy","334ff8d4-129b-5458-a3d8-555bc13dd296")]
    else:
        docs.extend([
            dict(codes,key=p+"student",stable_url=codes["stable_url"]+"#page=304",
                 locator="PDF image 304, printed p. 284, August 28, 1942 change 11; corrected 9-92 students entry, visually checked"),
            source(p+"ithaca","https://www.tcpl.org/sites/default/files/content/archive/ICD_1942L-Z.pdf#page=22",
                   "Ithaca City Directory, 1942, L–Z",None,"Tompkins County Public Library","1942",
                   "PDF image 22, Millspaugh listing gives a different forename; not an index match",B),
        ])
        orgs=[]
    cases={r:(c.name,BOX,OLD,3 if page==322 else 2,c.identity,c.status,None,c.assessment,
              f"Box {BOX}: {c.follow}",("army",*c.refs),finding.get((pg,r),[]))
           for (pg,r),c in CASES.items() if pg==page}
    batch=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,
                   reviewer="Before OSS: Box 527 documentary review")
    for a in batch["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        c=CASES[page,row]
        scope="rendered index, pinned Army name bands, eligible field comparisons, exact and variant searches, and cited candidate sources"
        a.update(query_text=f"{c.name}: {scope}.",query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Reviewed {scope}. Literal Army name band: {sum(c.counts)} records, not identified people.",
                 rejection_reasons=c.assessment)
    for doc in batch["sources"]:
        doc["access_date"]=DATE
    return batch


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End time precedes review start.")
    validate_baseline(db,archive)
    a,b=(page_bundle(db,page,started,completed) for page in (322,323))
    a["bundle_version"]="b1276-box527-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        a[key].extend(b[key])
    return a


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
