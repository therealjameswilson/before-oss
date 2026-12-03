"""Review Box 560, including Peter Nickles's first-hand OSS interview."""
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
OUT = ROOT / f"research/evidence-box560-recheck_batch-1296_{DATE}.json"
BOX = 560
C = "C_reputable_contemporary_or_scholarly"
WARREN, INITIALS, HARRY, PETER, NICK = (342,21),(342,28),(342,32),(342,33),(342,35)
NIELSEN = (343,3)
CORPS_ID = "37fe0e48-9745-5a0a-8e04-6be9bc7c5c91"
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=56"
UNION = "https://www.worldradiohistory.com/Archive-All-Music/International-Musician/30s/International-Musician-1933-10.pdf#page=4"
RADIO = "https://www.worldradiohistory.com/Archive-Radio-Craft/1940s/Radio-Craft-1940-06.pdf#page=5"
AFM = "https://www.afm.org/locals/the-philadelphia-musicians-union/"
MONMOUTH = "https://history.army.mil/portals/143/Images/Publications/catalog/30-17.pdf#page=278"
RG226 = "https://www.archives.gov/research/guide-fed-records/groups/226.html"
NAVAL = "https://archive.org/details/registerofcommis144unit"
HARRY_REPORT = "https://www.elia.org.gr/userfiles/pdf_archieve/1944%2011-1744%20OSS%20Missions%2C%20SOE%2C%20Georgiades%2C%20Pericles%2C%20Helios%20%5B25%20pgs%5D%20226-210-WN15277%20%28Admin%29.pdf#page=23"

CASES = {
    (342,20): Case("Virginia J Nichols",(0,0,1),"unresolved",ARCHIVE,
        "Caf-5 is the printed grade. The literal Army name differs on the initial, and later exact-name hits do not supply a wartime appointment and earlier workplace.",
        "Request signed middle name, initial civilian appointment and previous workplace."),
    WARREN: Case("Warren Nichols",(17,0,0),"high_confidence",ARCHIVE,
        "The name and nonshared protected reference agree on an Army record dated November 14, 1945, after OSS dissolution. It does not place the civilian category or any duty before OSS; other unanchored name-band entries cannot fill that gap.",
        "Request the original OSS file and preceding service or civilian papers; do not use the post-OSS Army date as a predecessor.",("end",)),
    (342,22): Case("Willard A Nichols",(3,1,11),"ambiguous",IDENTITY,
        "The exact protected search has no hit. Three Army entries agree on A, one lacks the initial, and the later same-name officer has not been linked to this indexed sergeant. Do not infer a promotion or use a namesake's earlier work.",
        "Verify signed middle name and protected field, first posting and pre-OSS employment.",("hq",)),
    (342,27): Case("Kathleen J Nicholson",(0,0,0),"unresolved",ARCHIVE,
        "The image reads Kathleen J and P-1. No exact or variant civilian lead establishes her appointment or pre-OSS employer.",
        "Request signed name, original civilian appointment and dated employer."),
    INITIALS: Case("R M Nicholson",(0,0,0),"unresolved",ARCHIVE,
        "The filing prints only R and M, without rank or protected field. Initials-only searching cannot select a full name; no phonetic expansion has been accepted.",
        "Request the signed full name and original appointment before matching external records."),
    (342,29): Case("Mary L Nickel",(0,0,0),"unresolved",ARCHIVE,
        "Caf-4 is not a workplace. Several similarly named records lack a wartime bridge; do not supply a namesake's employment.",
        "Obtain signed middle name and original civilian appointment, then check the signed work history."),
    (342,30): Case("Linda A Nickl",(0,0,0),"unresolved",ARCHIVE,
        "The print gives Nickl, not Nickel, and Caf-4. Candidates encountered in exact and variant searches lacked evidence connecting them to the dated filing.",
        "Request the signed spelling, first appointment and prior named workplace."),
    (342,31): Case("Cornelia E Nicklas",(0,0,0),"unresolved",ARCHIVE,
        "The distinctive name is unranked and has no protected field. Contemporary work did not emerge from exact and variant searches; a much later legal-news namesake is not wartime evidence.",
        "Confirm the signed full name and original appointment before looking for preceding work."),
    HARRY: Case("Harry G Nickles",(0,0,1),"confirmed",ARCHIVE,
        "The wartime OSS records confirm Lt. Harry G. Nickles, USNR. The July 1944 Naval Reserve OCR did not supply a concordant row; the edition and OCR are limited. A search co-hit substitutes Harry G. Armstrong for a different Nickles and does not document pre-OSS work.",
        "Get the original naval commission or orders and earliest dated OSS assignment; keep the documented wartime posting apart from pre-OSS history.",("harry","naval","hq")),
    (342,34): Case("Miriam D Nicklin",(0,0,0),"unresolved",ARCHIVE,
        "SP-5 is the exact printed grade; it supplies no employer or role title. Exact and alternate name searches did not bridge the civilian index entry to dated work.",
        "Request signed name, grade interpretation from the appointment and the named preceding workplace."),
    (342,38): Case("Helen O Nicol",(0,0,0),"unresolved",ARCHIVE,
        "The printed Nicol spelling and O initial are preserved. The exact death-index lead and similarly spelled directories do not establish her wartime appointment or employer.",
        "Determine the full signed name, original appointment and prior work."),
    (342,45): Case("Jack B Niedner",(0,0,0),"unresolved",ARCHIVE,
        "The printed eight-digit field produced no exact Army hit. Searches for the initialized name and variants found later leads but no corroborated wartime appointment; a postwar astronomy namesake supplies no predecessor.",
        "Inspect the signed name and protected reference, appointment or service orders and earlier work."),
    (343,2): Case("Edwin H Nielsen",(1,1,2),"ambiguous",IDENTITY,
        "One literal Army record agrees on H and another omits the initial. The unranked and unnumbered filing supplies no second bridge to an earlier unit or workplace.",
        "Request full signed name, original appointment and dated work or service."),
    NIELSEN: Case("Henry M Nielsen",(2,6,7),"ambiguous",IDENTITY,
        "The padded comparison and checked searchable Army register did not corroborate the printed field. The two compatible literal Army candidates, six missing initials and a historical Danish namesake do not identify the indexed second lieutenant.",
        "Verify signed commission, exact name, original service reference and preceding work or service.",("register","hq")),
}

# Name, literal band, date, occupation code, manual image, qualified category.
# Warren's post-OSS code is compared but not published as an earlier occupation.
CARDS = {
    WARREN: ("Warren Nichols",(17,0,0),"141145","480",None,None),
    PETER: ("Peter G Nickles",(1,0,1),"020942","024",171,"Musician or teacher of music"),
    NICK: ("Nick J Nickolas",(1,1,2),"090443","992",304,"Student"),
    (342,37): ("Meredith Z Nicodemus",(1,0,0),"130742","175",171,"Salesperson"),
    (343,4): ("Milton H Nielsen",(2,0,2),"070643","992",304,"Student"),
}
UNMATCHED={(342,22),(342,45)}


def validate_baseline(db,archive):
    selected={(r["source_page"],r["source_row_number"]) for r in
              audit_dispositions(db,limit=500,single_attempt=True)["people"] if r["box_number"]==BOX}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the 18 original one-log Box 560 dispositions.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,342,343,True,True)["rows"]
            if (r["page"],r["row"]) in selected}
    if fields.keys()!=CARDS.keys()|UNMATCHED|{NIELSEN}:
        raise ValueError("Recheck protected field eligibility.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k==NIELSEN else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[k][2:4],"enlistment")] if k in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected field comparison at {k}.")
    names=[]
    for pg,r,l,f,m,loc,rank in db.execute("""SELECT source_page,source_row_number,last_name,first_name,
        middle_name_or_initial,archive_location,rank_raw FROM source_records WHERE box_number=?""",(BOX,)):
        k=pg,r
        if k not in selected:
            continue
        if loc!=("230/86/37/04" if k==NICK else "230/86/37/05") or (k==PETER and rank!="T-4"):
            raise ValueError(f"Recheck printed location or grade at {k}.")
        names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected-{INITIALS}:
        raise ValueError("Recheck the pinned corpus or the literal name-band eligibility.")
    for k,c in bands.items():
        expected=CARDS[k][1] if k in CARDS else CASES[k].counts
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal Army name band at {k}.")


def page_bundle(db,page,started,completed):
    p=f"b1296-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,20 if page==342 else 2,BOX),locator=f"Printed p. {page}; checked Box 560 rows"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; protected field and literal-name comparison"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; dates and civilian occupation field"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"Formal OSS creation June 13, 1942; individual chronology checked separately",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; surname ranges only, not an individual jacket",A),
    ]
    orgs=[]
    if page==342:
        docs.extend([
            source(p+"end",RG226,"Records of the Office of Strategic Services (OSS), Record Group 226",None,
                   "National Archives and Records Administration",None,"Administrative history; OSS abolished effective October 1, 1945",A),
            dict(source(p+"board",BOARD,"OSS examination board interviews, Cairo","Office of Strategic Services","Hoover Institution Library & Archives",
                        "1944","PDF image 56; printed p. 53, interview XLVIII. Civilian music, September 1942 Army entry, Signal Corps and September 1943 OSS entry.",A),
                 document_number="Hoover digital media 331585"),
            source(p+"union",UNION,"The International Musician, October 1933: Local 77 report","American Federation of Musicians",
                   "American Federation of Musicians (World Radio History digital copy)","1933-10","PDF image 4, Philadelphia Local 77, transfer-issued list",A),
            source(p+"afm",AFM,"The Philadelphia Musicians’ Union",None,"American Federation of Musicians",
                   None,"Canonical Local 77 name; not an individual member record",B),
            source(p+"radio",RADIO,"Radio-Craft, June 1940: High-Speed Light Relay","Peter G. Nickles",
                   "Radcraft Publications (World Radio History digital copy)","1940-06","PDF image 5, printed p. 706: signed reader letter, Philadelphia; not paid work",C),
            source(p+"monmouth",MONMOUTH,"Getting the Message Through: A Branch History of the U.S. Army Signal Corps","Rebecca Robbins Raines",
                   "U.S. Army Center of Military History",None,"PDF image 278; wartime Signal Corps training at Fort Monmouth, not an individual roster",A),
            dict(source(p+"harry",HARRY_REPORT,"OSS Cairo security report, Greek mission records","Office of Strategic Services",
                        "Hellenic Literary and Historical Archive (ELIA-MIET)",None,"PDF image 23; names Lt. Harry G. Nickles, USNR, in wartime OSS service",A),
                 archival_identifier="RG 226, Entry 210, WN 15277"),
            source(p+"naval",NAVAL,"Register of Commissioned and Warrant Officers of the United States Naval Reserve",
                   "U.S. Navy","Government Printing Office (Smithsonian Libraries copy, Internet Archive)","1944-07-01",
                   "OCR searched for the indexed name and protected field; no corroboration, limited date and OCR",A),
        ])
        orgs=[existing_org(db,p+"signal",CORPS_ID),
              dict(key=p+"local77",canonical_name="Philadelphia Musicians’ Union, AFM Local 77",
                   historical_name="Local No. 77, Philadelphia, Pennsylvania",aliases=["AFM Local 77","Philadelphia Local 77"],
                   organization_type="musicians’ trade union",sector="labor_nonprofit_and_religion",
                   city="Philadelphia",state_or_region="Pennsylvania",country="United States",
                   normalization_notes="Local chapter, not an employer or a performing orchestra; the transfer notice supplies no destination.")]
    else:
        docs.append(source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
                           "Government Printing Office (Internet Archive scan)","1945",
                           "Searchable text; no corroborated Henry M. Nielsen surname-and-field linkage",A))
    for img in sorted({card[4] for k,card in CARDS.items() if k[0]==page and card[4]}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; checked civilian occupation categories"))

    def prior(k):
        return 2 if k[0]==343 or k[1]<=22 else 1

    cases={r:(c.name,BOX,OLD,prior((pg,r)),c.identity,c.status,None,c.assessment,
              f"Box {BOX}: {c.follow}",("army",*c.refs),[]) for (pg,r),c in CASES.items() if pg==page}
    for k,(name,_,entry,code,img,label) in CARDS.items():
        pg,r=k
        if pg!=page or k==WARREN:
            continue
        day=historical_entry_date(entry)
        match=f"The compatible name and nonshared protected field match the {day} Army enlistment card."
        follow="Request the dated first OSS orders and the named prior workplace or school."
        ctx=["army","tech","timeline",f"code-{img}"]
        if k==PETER:
            match=("The first-hand OSS interview and the Army card both agree with the name and nonshared protected reference in the index. "
                   "The interview heading gives technician fifth grade; the index gives T-4. The grades are retained as separate records.")
            follow="Find the orchestra name and booking or payroll records, the first OSS orders and any posting after Fort Monmouth."
            ctx.extend(["board","union","afm","radio","monmouth"])
            roles=[
                result("signal","Signal Corps","Radio work at Fort Monmouth","military_assignment","confirmed",A,
                       "Army entry September 1942; OSS entry September 1943; training dates unknown","documented_prewar",
                       "In his OSS interview, Nickles recalls entering the Army in the Signal Corps, going to Fort Monmouth for radio work, and joining OSS in September 1943.",
                       "The Army card dates his September 1942 entry. The interview names the earlier branch and station but does not establish the last unit before transfer or exact training dates.",
                       ("board",),("army","tech","monmouth"),location=(None,"New Jersey","United States")),
                result(None,None,"Violinist and orchestra leader","professional_affiliation","confirmed",A,
                       "Civilian life before September 1942 Army entry; engagement dates unknown","documented_prewar",
                       "Nickles told the OSS board that he had played violin and had his own orchestra in civilian life.",
                       "The matching 1942 Army card's music category supports the occupation. No business name, client, venue, contract, payroll or proof that it was his final job is documented.",
                       ("board",),("army","code-171")),
                result("local77","Local No. 77, Philadelphia, Pa.","Musicians’ union affiliation","professional_affiliation","high",A,
                       "Transfer listed October 1933; start, end and transfer destination unknown","documented_prewar",
                       "The October 1933 International Musician lists Peter G. Nickles under transfers issued by Philadelphia Local 77.",
                       "The rare initialized name, wartime first-person music history and independently documented Philadelphia link support the match. The notice establishes a union connection, not where he worked or whether he used the transfer.",
                       ("union",),("board","radio","afm"),location=("Philadelphia","Pennsylvania","United States")),
            ]
            cases[r]=(name,BOX,OLD,prior(k),"confirmed",TEMPORAL,None,match,f"Box {BOX}: {follow}",tuple(ctx),roles)
            continue
        if k==NICK:
            follow+=" The printed shelf location is 230/86/37/04."
        roles=[result(None,None,f"{label} (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                      f"Recorded {day}","temporal_relation_uncertain",
                      f"The matched Army card records civilian category {code}: {label.lower()}.",
                      "This date follows formal OSS creation. The entry names no school or employer and does not date the work or study relative to the first individual OSS appointment.",
                      ("army",f"code-{img}"),("tech","timeline"))]
        cases[r]=(name,BOX,OLD,prior(k),"high_confidence",OCCUPATION,None,match,f"Box {BOX}: {follow}",tuple(ctx),roles)
    out=assemble(db,started,completed,docs,orgs,cases,page=page,prefix=p,reviewer="Before OSS: Box 560 documentary review")
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        band=CARDS[k][1] if k in CARDS else CASES[k].counts
        note=("Given name indexed only as an initial; excluded from the literal Army band." if k==INITIALS else
              f"Literal Army name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial. Records, not people.")
        reject=("The interview does not name an orchestra, pay, venue or last Signal Corps duty immediately before transfer."
                if k==PETER else cases[r][7])
        a.update(query_text=f"{cases[r][0]}: printed filing, protected and literal Army checks, exact and variant earlier work and official-source research.",
                 query_variant_type="single_log_disposition_manual_revisit",research_notes=note,rejection_reasons=reject)
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    out,right=(page_bundle(db,page,started,completed) for page in (342,343))
    out["bundle_version"]="b1296-box560-v1"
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
