"""Recheck Box 552 and document the General Foods-to-OSS pathway for Natirbov."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import (
    ARMY_BULK_MEMBER, ARMY_RECORD_LENGTH, ARMY_BULK_RECORDS, ARMY_BULK_SHA256, historical_entry_date,
)
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, Case, existing_org
from scripts.generate_batch1281_box542_recheck import OLD, VERIFIED
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
BOX = 552
PAGE = 338
P = "b1291-p338-"
OUT = ROOT / f"research/evidence-box552-recheck_batch-1291_{DATE}.json"
C = "C_reputable_contemporary_or_scholarly"
POST = "https://www.washingtonpost.com/archive/local/2002/02/05/obituaries/ade9aafb-610f-458c-b73a-6f9b97d2a3a8/"
PURDUE = "https://archives.lib.purdue.edu/repositories/2/archival_objects/54395"
GEORGETOWN = "https://findingaids.library.georgetown.edu/repositories/12/archival_objects/1348909"
STATE_GUIDE = "https://www.governmentattic.org/3docs/35StateDeptSSGuides_2000-2006.pdf#page=601"
FOODS_ID = "202508dd-feac-530f-a328-f93de65b22d0"
GU_ID = "b9d4129e-c34a-5bf9-b43c-2452b39b0d53"
NATIRBOV = 14

CASES = {
    8: Case("Dora C Natalie",(0,0,0),"unresolved",ARCHIVE,
        "The render gives Natalie and Caf-1; this is a grade, not an employer. Exact and variant searches did not identify an earlier office or workplace.",
        "Request signed name, original civilian appointment and earlier employer. Do not connect Richard Natali by surname."),
    9: Case("Jean M Nater",(1,0,0),"ambiguous",IDENTITY,
        "One Army name-band record agrees with Jean M., but the padded comparison-only field has no hit and the checked register supplied no corroborating field. The indexed first lieutenant cannot be assigned that name band's occupation.",
        "Get the signed full name and commission, branch or Allied service record and predecessor work.",("register","hq")),
    11: Case("Irwin M Nathanson",(0,0,1),"unresolved",ARCHIVE,
        "The index prints NO CO. The one literal Army forename and surname record has a different middle initial. Neither that record nor later namesakes establish the wartime identity or earlier work.",
        "Confirm the original annotation, signed middle name and first appointment before choosing a predecessor."),
    13: Case("Blanche L Nations",(0,0,0),"unresolved",ARCHIVE,
        "The render shows Blanche L without a grade or protected record field. Dated exact and variant leads did not bridge an earlier workplace to the filing.",
        "Request signed name, alternate surname if recorded, branch or civilian appointment, and work history."),
    25: Case("Jack R Naylor",(0,2,6),"ambiguous",IDENTITY,
        "None of the literal Army records gives middle initial R; two omit the initial. The six-digit field is outside the enlisted test and the checked register did not supply a surname-and-field match. The indexed lieutenant colonel remains unlinked to any namesake.",
        "Find signed commission, earliest unit and prior work. Keep Herman E. and Glenn R. Naylor separate.",("register","hq")),
    26: Case("Josephine Naymark",(0,0,0),"ambiguous",IDENTITY,
        "The civilian filing has Caf-5 and no middle initial or protected field. The prior alternative name was derived from a relative's obituary and independently verified employment or an OSS match remains absent.",
        "Get signed name, any previous surname and civilian appointment. Do not assign a relative's work or treat the proposed name as confirmed."),
    27: Case("John Nazzarro",(0,0,0),"unresolved",ARCHIVE,
        "The render confirms Nazzarro and 1st Lt. The six-digit field is outside the enlisted test and the checked register did not corroborate it. Other spellings are search variants, not a signed identity.",
        "Verify signed spelling, commission or branch and earlier posting or work.",("register","hq")),
}

# Indexed name, literal name band, entry date code, civilian code, codebook image, label.
CARDS = {
    7: ("Richard Natali",(1,0,0),"170942","949",174,"Transportation work, not elsewhere classified"),
    12: ("Arthur R Natho",(1,0,0),"230643","097",171,"Manager or official, not elsewhere classified"),
    15: ("Anthony E Natoli",(1,4,8),"280942","619",173,"Textile manufacturing work, not elsewhere classified"),
    17: ("Lambro J Naumoff",(1,0,0),"030743","682",174,"Foundry work, not elsewhere classified"),
    20: ("Santos C Navarro",(1,0,1),"240444","316",172,"General farmhand"),
    22: ("Walter T Nawrocki",(2,1,4),"131042","499",174,"Electrical machinery or accessory manufacturing, not elsewhere classified"),
    23: ("Glenn R Naylor",(1,1,1),"180144","992",304,"Student"),
    24: ("Herman E Naylor Jr.",(0,1,0),"170443","105",171,"General office clerk"),
}
DAMAGED_GIVEN_NAME = 24


def validate_baseline(db,archive):
    expected_rows=CASES.keys()|CARDS.keys()|{NATIRBOV}
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if selected!={(PAGE,r) for r in expected_rows}:
        raise ValueError("Recheck the original 16 one-log Box 552 dispositions.")
    if db.execute("SELECT count(*) FROM source_records WHERE last_name='Natirbov' COLLATE NOCASE").fetchone()!=(1,):
        raise ValueError("The distinctive Natirbov surname is no longer unique in the index.")
    fields={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if (PAGE,r["row"]) in selected}
    if fields.keys()!=CARDS.keys()|{9}:
        raise ValueError("Recheck Army comparison eligibility.")
    for r,f in fields.items():
        basis="seven_digit_zero_padded_lead" if r==9 else "exact_eight_digit"
        aligns="name_conflict" if r==DAMAGED_GIVEN_NAME else "name_agrees"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[(aligns,*CARDS[r][2:4],"enlistment")] if r in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected comparison at {PAGE}/{r}.")
    names=[]
    for r,l,f,m,loc,s in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
        archive_location,serial_number_normalized FROM source_records WHERE box_number=? AND source_page=?""",(BOX,PAGE)):
        if (PAGE,r) not in selected:
            continue
        if loc!="230/86/37/04" or (r in {25,27} and len(s or "")!=6):
            raise ValueError(f"Recheck printed location or officer field length at {PAGE}/{r}.")
        names.append((r,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as stream:
        bands,n,sha=count_candidate_prefixes(names,stream)
        if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=expected_rows:
            raise ValueError("Recheck the Army corpus or literal bands.")
        o=fields[DAMAGED_GIVEN_NAME]["matches"][0]["record_ordinal"]
        stream.seek((o-1)*ARMY_RECORD_LENGTH)
        card=stream.read(ARMY_RECORD_LENGTH)
        if " ".join(card[8:32].decode("ascii").split())!="NAYLOR HE MAN E JR":
            raise ValueError("Recheck the damaged Army name transcription.")
    for r,c in bands.items():
        expected=(0,0,0) if r==NATIRBOV else CARDS[r][1] if r in CARDS else CASES[r].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal Army-name band at {PAGE}/{r}.")


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,7,BOX),locator="Printed p. 338, selected Box 552 records"),
        dict(army,key=P+"army",locator="Pinned 9,200,232-record extract; seven exact names and one reviewed damaged given name"),
        dict(tech,key=P+"tech",locator="PDF images 44–46; enlistment date and civilian field"),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"Formal OSS creation on June 13, 1942; not an individual accession date",A),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; branch and surname ranges, not individual file inspection",A),
        source(P+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
               "Government Printing Office (Internet Archive scan)","1945","Searchable text; no concordant surname and printed reference for the three officers",A),
        source(P+"post",POST,"Obituaries: Malia Guirey Natirbov",None,"The Washington Post","2002-02-05",
               "Natirbov entry; specifically reports General Foods advertising before OSS and 1935 Georgetown graduation",C),
        source(P+"foods-archive",PURDUE,"General Foods Corporation, 1940",None,"Purdue University Archives and Special Collections",
               "1940","Contemporaneously dated corporate finding-aid item; historical organization name only",B),
        source(P+"gu-archive",GEORGETOWN,"Commencement 1935 - Programs",None,"Georgetown University Archives",
               "1935","Collection pointer to confirm reported degree; not itself an inspected individual commencement entry",B),
        source(P+"state-guide",STATE_GUIDE,"U.S. Department of State Self Study Guides: Caucasus bibliography",
               "United States Department of State","GovernmentAttic.org reproduction","2000–2006",
               "Previously reviewed guide: spelling Malia Giurey Natirbov and wartime translator context; not independent employer evidence",
               "D_correlative_or_secondary"),
    ]
    for img in sorted({card[4] for card in CARDS.values()}):
        docs.append(dict(codes,key=P+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; visually checked historical civilian category"))
    orgs=[existing_org(db,P+"foods",FOODS_ID),existing_org(db,P+"georgetown",GU_ID)]
    cases={r:(c.name,BOX,OLD,1,c.identity,c.status,None,c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[])
           for r,c in CASES.items()}
    for r,(name,_,entry,code,img,label) in CARDS.items():
        day=historical_entry_date(entry)
        identity="The indexed name and nonshared protected reference match the Army enlistment card."
        if r==DAMAGED_GIVEN_NAME:
            identity=("The nonshared reference, surname, middle initial and Jr. suffix agree. The Army given name "
                      "reads HE MAN; the print index gives Herman. This transcription discrepancy is retained, not installed as another name.")
        roles=[result(None,None,label if code=="992" else f"{label} (Army civilian category)",
                      "student" if code=="992" else "unknown","medium",A,f"Recorded {day}","temporal_relation_uncertain",
                      f"The matched Army card for {name} records civilian category {code}: {label.lower()}.",
                      "The card postdates formal OSS creation. It names no workplace or school and does not date the work or study relative to the individual's first OSS assignment.",
                      ("army",f"code-{img}"),("tech","timeline"))]
        cases[r]=(name,BOX,OLD,1,"high_confidence",OCCUPATION,None,identity,
                  f"Box {BOX}: Obtain named workplace or school and dates, and the first dated OSS posting.",
                  ("army","tech","timeline",f"code-{img}"),roles)
    match=("The index's unique surname and full initialized name agree with the obituary's Malia Guirey Natirbov. "
           "The obituary specifically documents his OSS service. The previously reviewed State guide gives Malia Giurey "
           "Natirbov with compatible wartime liaison and translation context. Both expansions are retained as sourced variants; "
           "neither changes the printed name.")
    roles=[
        result("foods","General Foods Inc.","Advertising executive","employment","high",C,
               "Before joining OSS during World War II; exact job and accession dates unknown","explicit_immediate",
               "The Washington Post obituary reports that Malia Guirey Natirbov was an advertising executive at General Foods before he joined OSS.",
               "The source explicitly connects the job to OSS entry. Its wording General Foods Inc. is retained, with General Foods Corporation used for the documented wartime organization name. No separate military-predecessor claim is made.",
               ("post",),("foods-archive","state-guide"),immediate=True,field="named"),
        result("georgetown","Georgetown University","Student; degree reported in 1935","student","medium",C,
               "1935 graduation reported; enrollment and later degree dates not established","documented_prewar",
               "The obituary reports that Natirbov graduated from Georgetown University in 1935 and received a master's degree in foreign affairs, without giving the master's date.",
               "The reported 1935 degree predates OSS. The archive catalog supplies a follow-up pointer, not independent verification of his enrollment or a degree. Study is not employment.",
               ("post",),("gu-archive",),end="1935",location=("Washington","District of Columbia","United States")),
    ]
    cases[NATIRBOV]=("Malia G Natirbov",BOX,OLD,1,"high_confidence",VERIFIED,
                     ["Malia Guirey Natirbov","Malia Giurey Natirbov","Natirbov, Malia G"],match,
                     f"Box {BOX}: Check the first OSS appointment and signed application for exact employment dates, office and department; verify 1935 degree in the commencement program.",
                     ("post","foods-archive","gu-archive","state-guide"),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,reviewer="Before OSS: Box 552 documentary recheck")
    out["bundle_version"]="b1291-box552-v1"
    for doc in out["sources"]:
        doc["access_date"]="2026-10-03" if doc["key"]==P+"state-guide" else DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        band=(0,0,0) if r==NATIRBOV else CARDS[r][1] if r in CARDS else CASES[r].counts
        a.update(query_text=f"{cases[r][0]}: printed filing, literal and eligible reference review, exact and variant dated service or employment sources.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} different initial. Records, not people.",
                 rejection_reasons=cases[r][7])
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
