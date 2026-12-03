"""Recheck Box 558 and add documentary evidence to the separate Neumann file."""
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, OLD, Case, existing_org
from scripts.generate_batch1281_box542_recheck import VERIFIED
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
OUT = ROOT / f"research/evidence-box558-recheck_batch-1294_{DATE}.json"
C = "C_reputable_contemporary_or_scholarly"
BOX, PAGE = 558, 341
BASELINE_ATTEMPTS = 2  # One nonplanned review and one older planned entry per selected profile.
WILLIAM, NEWMANN, NEWMARK, NEWTON = 27, 30, 31, 41
NEUMANN_ID = "9d917a08-06a5-5ec3-bebf-5c43b422a5aa"
LSE_ID = "7a785aa0-2bd7-53e4-9c81-59fa927ae11b"
PAIR = "review:neumann-newmann-entry224"
LETTER = "https://agso.uni-graz.at/archive/manheim/en/8_down/dlfiles/neumann.pdf#page=1"
GRAZ = "https://agso.uni-graz.at/archive/manheim/en/4_gb/neumann.htm"
KIT = "https://katalog.bibliothek.kit.edu/bib/39446"
BERLIN = "https://www.polsoz.fu-berlin.de/en/polwiss/osi/geschichte_profil/index.html"
FU = "https://userpage.fu-berlin.de/chronik/b-picts/1949-1960/franz-neumann.html"
NAVAL = "https://archive.org/details/registerofcommis144unit"
POST = "https://www.legacy.com/us/obituaries/washingtonpost/name/margaret-newsham-obituary?id=5490419"
AFIO = "https://www.cia.gov/readingroom/docs/CIA-RDP88-01315R000100500001-1.pdf#page=77"

CASES = {
    25: Case("Richard R Newman",(0,4,60),"ambiguous",IDENTITY,
        "Four Army cards omit the middle initial, and 60 other literal candidates differ on it. The unranked index entry has no protected reference. Exact searches did not bridge a dated civic or military record to this filing.",
        "Request a signed full name, original appointment and prior civilian work."),
    26: Case("Sarah Newman",(0,0,0),"unresolved",ARCHIVE,
        "P-2 is the printed grade, not a workplace. Exact and variant searches returned no uniquely linked wartime appointment or dated earlier employment.",
        "Request signed full name, possible prior surname and application or initial appointment."),
    WILLIAM: Case("William L Newman",(6,13,140),"high_confidence",ARCHIVE,
        "Rows 27 and 28 repeat the exact initialized name, protected field, box and shelf location; only row 27 prints 1st Lt. The linked index identity is not a match to an outside namesake. The padded enlisted comparison and searchable 1945 Army Register did not corroborate the officer's field.",
        "Use both printed rows to request one indexed jacket, confirm commission/branch and obtain dated earlier work. Preserve both source rows.",("register","hq")),
    29: Case("Zelda R Newman",(0,0,0),"unresolved",ARCHIVE,
        "The printed Caf-2 grade is not an employer. Later exact-name memorial leads lack a dated earlier affiliation and concordant wartime identity.",
        "Request signed middle name, original civilian appointment and predecessor work."),
    NEWMANN: Case("Franz L Newmann",(0,0,0),"ambiguous",IDENTITY,
        "The render confirms Newmann in Box 558, with a blank grade and no protected field. The similar Franz L Neumann in Box 557 has P-7 and independently documented OSS service. The similar initialized name merits a two-file comparison, not a merge or reuse of the scholar's earlier roles.",
        "Compare signed names, original applications and appointment dates in Boxes 557 and 558. Retain the Box 558 history as unresolved.",("index-peer","scholar")),
    NEWMARK: Case("Stephen M Newmark",(0,0,0),"unresolved",ARCHIVE,
        "The original prints Lt JG and a six-digit field. The July 1944 Naval Reserve register OCR did not yield a concordant name or field. Its date and imperfect transcription do not rule out a later appointment or prove a branch.",
        "Request the original commission or officer jacket, including a later Navy register check and first dated posting. Do not reinterpret the short field as an Army enlisted number.",("naval","hq")),
    33: Case("Barbara W Newsham",(0,0,0),"unresolved",ARCHIVE,
        "The unnumbered Caf-3 listing has no dated appointment or employer bridge. The documented wartime career of Margaret Newsham is evidence for a different given name; it is not assigned here.",
        "Verify signed middle name, first appointment and pre-OSS work; retain Barbara separately from Margaret and Richard.",("post",)),
    34: Case("Richard A Newsham",(0,0,1),"ambiguous",IDENTITY,
        "A later exact-name lead describes a CIA geographer, and a postwar association newsletter supplies the same initialized name. Neither shows the date or nature of the indexed P-5 OSS appointment or an earlier employer. The literal Army name differs on middle initial.",
        "Locate a personnel or geographic-division record that confirms full name, wartime assignment and earlier work; do not project the later CIA career backward.",("post","afio")),
    36: Case("Rubye Newsome",(0,0,0),"unresolved",ARCHIVE,
        "The image confirms Rubye and Caf-2. Dated newspaper and institutional searches yielded no corroborated earlier workplace. References to other Rubyes and other Newsomes in the same document are not a match.",
        "Request signed name, original civilian application and earlier employer."),
    37: Case("William S Newsome",(2,4,27),"ambiguous",IDENTITY,
        "Two literal Army cards agree on S and four omit the initial. The index has neither rank nor protected field. Later veteran-name results do not provide a second identifier or connect a particular service to OSS.",
        "Find signed middle name, original service or appointment reference and earlier dates; do not assign one namesake's posting."),
    38: Case("Margaret J Newson",(0,0,0),"unresolved",ARCHIVE,
        "The image gives Newson, not Newsom or Newsome. The Caf-4 grade is not an employer, and variant searches did not bridge any candidate to the wartime filing.",
        "Request signed surname and appointment, then verify the last pre-OSS work."),
    39: Case("Doris C Newton",(0,0,1),"unresolved",ARCHIVE,
        "The lone literal Army name differs on the middle initial. Later exact-name hits do not match the indexed civilian wartime grade with a dated identity or workplace.",
        "Request signed middle name, civilian appointment and earlier work history."),
}

# Name, literal Army name band, recorded date, occupation code, reference image, label, layout.
CARDS = {
    23: ("Martin D Newman",(1,5,3),"031242","992",304,"Student","enlisted_reserve_corps"),
    24: ("Morton Newman",(4,0,0),"290443","992",304,"Student","enlistment"),
    NEWTON: ("Vidma Newton",(1,0,0),"280443","416",173,"Loom fixer","enlistment"),
}


def validate_baseline(db,archive):
    selected={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
              if (r["source_page"],r["box_number"])==(PAGE,BOX)}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Recheck the 15 one-log Box 558 dispositions.")
    matched={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in selected|{28}}
    if matched.keys()!=CARDS.keys()|{27,28}:
        raise ValueError("Recheck eligible protected comparisons.")
    for r,f in matched.items():
        basis="exact_eight_digit" if r in CARDS else "seven_digit_zero_padded_lead"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[r][2:4],CARDS[r][-1])] if r in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck protected field at page {PAGE}, row {r}.")
    names=[]
    for r,l,f,m,loc,serial in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial,
        archive_location,serial_number_normalized FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)):
        if r not in selected:
            continue
        if loc!=("230/86/37/04" if r==NEWTON else "230/86/37/05") or (r==NEWMARK and len(serial or "")!=6):
            raise ValueError(f"Recheck printed location or naval field at {PAGE}/{r}.")
        names.append((r,l,f,m))
    if len({matched[r]["person_id"] for r in (27,28)})!=1:
        raise ValueError("Recheck the existing two-row William L. Newman identity.")
    sameness,=db.execute("""SELECT count(*) FROM source_records a JOIN source_records b
        ON a.serial_number_normalized=b.serial_number_normalized AND a.box_number=b.box_number
        AND a.archive_location=b.archive_location AND a.display_name=b.display_name
        WHERE a.source_page=341 AND b.source_page=341 AND a.source_row_number=27 AND b.source_row_number=28""").fetchone()
    if sameness!=1:
        raise ValueError("Recheck the non-name source bridge between the Newman rows.")
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected:
        raise ValueError("Recheck the pinned Army corpus and literal-name eligibility.")
    for r,c in bands.items():
        expected=CASES[r].counts if r in CASES else CARDS[r][1]
        if (c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])!=expected:
            raise ValueError(f"Recheck literal Army name band at {PAGE}/{r}.")


def cohort_bundle(db,started,completed):
    p="b1294-p341-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,PAGE,23,BOX),locator="Printed p. 341; selected Box 558 records, including William L. Newman rows 27–28"),
        dict(index_doc(idx,p,340,40,557),key=p+"index-peer",locator="Printed p. 340 row 40; Franz L. Neumann, P-7, distinct from Box 558"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record extract; three exact compatible names and nonshared references"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; Enlisted Reserve Corps and enlistment layouts"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives and Records Administration",
               None,"Formal OSS creation June 13, 1942; not individual entry",A),
        source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
               "Government Printing Office (Internet Archive scan)","1945","Searchable text; no corroborated William L. Newman protected reference",A),
        source(p+"naval",NAVAL,"Register of Commissioned and Warrant Officers of the United States Naval Reserve",
               "U.S. Navy","Government Printing Office (Smithsonian Libraries copy, Internet Archive)","1944-07-01",
               "Searchable transcription; check is limited by OCR and edition date",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; rank and surname ranges, not individual file review",A),
        source(p+"scholar",FU,"Franz Leopold Neumann in the Freie Universität Berlin chronology",None,
               "Freie Universität Berlin",None,"Identifies the political scientist and OSS service; does not tie him to the Box 558 spelling",B),
        source(p+"post",POST,"Margaret Newsham obituary",None,"The Washington Post (Legacy reproduction)","2003",
               "Career paragraph identifies Richard A. Newsham as a later CIA geographer and documents Margaret's distinct work",C),
        dict(source(p+"afio",AFIO,"AFIO newsletter, Winter 1987",None,"Association of Former Intelligence Officers; CIA Reading Room copy",
                    "1987","PDF image 77, name-list column; later name context only, not evidence of employment",C),
             document_number="CIA-RDP88-01315R000100500001-1"),
    ]
    for img in sorted({v[4] for v in CARDS.values()}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; visually checked category"))
    cases={r:(c.name,BOX,OLD,BASELINE_ATTEMPTS,c.identity,c.status,None,c.assessment,
              f"Box {BOX}: {c.follow}",("army",*c.refs),[]) for r,c in CASES.items()}
    for r,(name,_,entry,code,img,label,layout) in CARDS.items():
        day=historical_entry_date(entry)
        reserve=layout=="enlisted_reserve_corps"
        card="Enlisted Reserve Corps card" if reserve else "Army enlistment card"
        identity=f"The compatible name and nonshared protected reference match the {day} {card}."
        follow=("Request the named school and first dated enrollment and OSS assignment." if code=="992" else
                "Request the named textile mill and employment dates plus the first dated OSS posting. Printed shelf location: 230/86/37/04.")
        timing="The card postdates formal OSS creation. It does not name a school or employer or establish timing relative to individual OSS entry."
        if reserve:
            timing+=" Reserve entry is not an active-duty induction date."
            follow+=" Confirm the reserve-to-active orders separately."
        roles=[result(None,None,f"{label} (Army civilian category)","student" if code=="992" else "unknown","medium",A,
                      f"Recorded {day}","temporal_relation_uncertain",f"The matched {card} records civilian category {code}: {label.lower()}.",
                      timing,("army",f"code-{img}"),("tech","timeline"))]
        cases[r]=(name,BOX,OLD,BASELINE_ATTEMPTS,"high_confidence",OCCUPATION,None,identity,f"Box {BOX}: {follow}",
                  ("army","tech","timeline",f"code-{img}"),roles)
    out=assemble(db,started,completed,docs,[],cases,page=PAGE,prefix=p,reviewer="Before OSS: Box 558 and the separate Neumann filing")
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        band=CARDS[r][1] if r in CARDS else CASES[r].counts
        a.update(query_text=f"{cases[r][0]}: printed filing, literal and eligible Army comparisons, exact and variant dated service or civilian sources.",
                 query_variant_type="single_log_disposition_manual_revisit",
                 research_notes=f"Literal Army name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial. Records, not people.",
                 rejection_reasons=cases[r][7])
        if r==NEWMANN:
            for u in out["person_updates"]:
                if u["person_id"]==a["person_id"]:
                    u["possible_duplicate_group"]=PAIR
    return out


def scholar_bundle(db,started,completed):
    p="b1294-p340-"
    pid,match,next_action=db.execute("""SELECT p.person_id,p.identity_evidence,p.next_action
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=340 AND s.source_row_number=40""").fetchone()
    if pid!=NEUMANN_ID:
        raise ValueError("The established Franz L. Neumann identity changed.")
    idx,*_=official()
    docs=[
        index_doc(idx,p,340,40,557),
        dict(source(p+"letter",LETTER,"Franz L. Neumann to Ernest Manheim","Franz L. Neumann",
                    "Archives for the History of Sociology in Austria, Graz","1937-03-11",
                    "PDF image 1; dated letterhead and statement of three-week appointment as forum leader",A),
             archival_identifier="Ernest Manheim papers, 31/1"),
        source(p+"bio",GRAZ,"Franz L. Neumann to Ernest Manheim, with biographical commentary","Reinhard Müller",
               "Archives for the History of Sociology in Austria, Graz",None,"Note 1; Berlin lecturing years and LSE doctorate",B),
        source(p+"thesis",KIT,"Die Herrschaft des Gesetzes: bibliographic record","Franz L. Neumann",
               "Karlsruhe Institute of Technology Library",None,"Dissertation note identifies London School of Economics, 1936",B),
        source(p+"berlin",BERLIN,"History of the Otto Suhr Institute",None,"Freie Universität Berlin",None,
               "Identifies its predecessor as the Deutsche Hochschule für Politik, founded 1920; not a personnel source",B),
    ]
    orgs=[
        existing_org(db,p+"lse",LSE_ID),
        dict(key=p+"forum",canonical_name="Des Moines Public Schools, Division of Public Forums",
             historical_name="Division of Public Forums, Department of Adult Education, Des Moines Public Schools",
             organization_type="municipal adult-education unit",sector="state_or_local_government",city="Des Moines",
             state_or_region="Iowa",country="United States",normalization_notes="Local unit as named on Neumann's 1937 letterhead; federal sponsorship is not employment."),
        dict(key=p+"dhfp",canonical_name="Deutsche Hochschule für Politik",historical_name="Deutsche Hochschule für Politik",
             aliases=["German Academy for Politics"],organization_type="school of political education",
             sector="academia_and_research",city="Berlin",country="Germany",
             normalization_notes="Historical institution, not the postwar Otto Suhr Institute that traces its origins to the academy."),
    ]
    roles=[
        result("forum","Des Moines Public Schools, Department of Adult Education, Division of Public Forums",
               "Forum leader","professional_affiliation","high",A,"Three weeks, in progress on March 11, 1937","documented_prewar",
               "In a March 11, 1937 letter on Des Moines Public Schools letterhead, Neumann describes serving as a forum leader for three weeks.",
               "The letter establishes the assignment and its then-current date, but not the first or last day, pay, or an employment contract.",
               ("letter",),start=None,location=("Des Moines","Iowa","United States")),
        result("lse","London School of Economics","Doctoral student","student","high",B,"Dissertation dated 1936; exact enrollment dates unknown",
               "documented_prewar","The Graz biographical note and Karlsruhe library record document Neumann's London School of Economics doctorate or dissertation in 1936.",
               "The dissertation identifies doctoral study before his U.S. work. It does not establish employment by the London School of Economics.",
               ("bio","thesis"),end="1936",location=("London",None,"United Kingdom")),
        result("dhfp","Hochschule für Politik","Lecturer","professional_affiliation","medium",B,"1928–1933, as reported in the archive note",
               "documented_prewar","The Graz editor identifies Neumann as a lecturer at the Hochschule für Politik in Berlin from 1928 to 1933.",
               "Institutional history establishes the historical academy name but is not a second personnel source. Terms and pay have not been verified.",
               ("bio",),("berlin",),start="1928",end="1933",location=("Berlin",None,"Germany")),
    ]
    follow=(next_action or "Box 557: Verify the dated pre-OSS transition.")+" Compare the signed Box 557 and Box 558 applications before resolving the two indexed spellings."
    case=("Franz L Neumann",557,VERIFIED,2,"high_confidence",VERIFIED,None,match,follow,(),roles)
    out=assemble(db,started,completed,docs,orgs,{40:case},page=340,prefix=p)
    out["person_updates"][0]["possible_duplicate_group"]=PAIR
    out["research_attempts"][0].update(
        query_text="Franz L Neumann: signed 1937 Des Moines assignment, bibliography of 1936 London dissertation, Berlin lecture chronology.",
        query_variant_type="archival_correspondence_and_bibliography",
        rejection_reasons="Do not assign these roles to the separate Franz L Newmann filing or treat teaching, study and the Des Moines assignment as confirmed payroll.",
    )
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    validate_baseline(db,archive)
    out=cohort_bundle(db,started,completed)
    other=scholar_bundle(db,started,completed)
    out["bundle_version"]="b1294-box558-neumann-v1"
    for key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
        out[key].extend(other[key])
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
