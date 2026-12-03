"""Close the Box 583 recheck with individually sourced career distinctions."""

import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import historical_entry_date
from scripts.compare_reviewed_army_fields import compare
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE, index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1318_box582_closeout import CASES as PREVIOUS

DATE, PAGE, BOX, LOC = "2026-12-03", 356, 583, "230/86/38/02"
P = "b1319-p356-"
OUT = ROOT / f"research/evidence-box583-closeout_batch-1319_{DATE}.json"
EARLIER_GREEK = ROOT / "research/evidence-page356-panzarella-papoulias-review_batch-732_2026-10-04.json"
U,H,AMB,PROB,CONF,CF,CS = "unresolved","high_confidence","ambiguous","probable","confirmed","conflicting","conflicting_sources"
PANT, PANZ, PAONE, PAPAGE, PAPAJ, PAPALE, PAPANU, PAPAY, PAPAZ = 20,24,26,30,31,32,33,36,37
PAPAZ_AF = "george-papazoglou-122nd-b732"
BOARD = "https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full"
SWAN = "https://www.casemine.com/judgement/us/5914ca23add7b049347f7f8a"
AHEPA45 = "https://ahepahistory.org/AHEPA-Magazines/1945-Ahepa-Magazines-Opt.pdf#page=99"
AHEPA61 = "https://ahepahistory.org/AHEPA-Magazines/1961-Ahepa-Magazines-Opt.pdf#page=14"

CASES = {
    16:("Pietro Panaro",None,ARCHIVE,2,U,ARCHIVE,
        "The ungraded Pietro filing is separate from the documented Corporal Anthony Panaro. The similar surname does not transfer his earlier Army or machine-shop evidence.",
        "Check the complete signed given name, nationality, service and prior work.",("anthony-index",)),
    PANT:("Guido Pantaleoni","Lt Col","verified_employer_found",2,CONF,"verified_employer_found",
          "The earlier Reavis & Pantaleoni role and identity remain verified. A dated 1928 legal exchange places Guido Pantaleoni at White & Case's Paris office, and Reese Alsop's 1935 letter independently identifies him with White & Case in the 1934 bar effort. These are earlier practice evidence, not proof that he accepted a partnership or held one continuously.",
          "Check dated office appointments and any military service between the later Reavis practice and his first OSS posting.",
          ("swan","alsop","pantaleoni-firm")),
    21:("Nicholas G Pantelias","T/Sgt",ARCHIVE,2,PROB,IDENTITY,
        "A cemetery register transcription agrees on full initialized name and technical sergeant rank, and names the U.S. Army Quartermaster Corps. The eligible protected Army comparison is empty; the later register does not date that assignment or link its candidate to this filing.",
        "Cross-check the signed service number and dated Quartermaster Corps orders before assigning the role.",("pantelias-register",)),
    23:("Giacomo Panza",None,ARCHIVE,2,U,ARCHIVE,
        "Panza is printed without grade or protected reference. Italian military and same-surname results do not identify the indexed person or a prior role.",
        "Obtain the signed name and any Italian or Allied service and locality clues before further searching.",()),
    PANZ:("Neal M Panzarella","T-4",ARCHIVE,4,H,TEMPORAL,
          "The exact Army card dates October 1942 enlistment and lists a janitor/sexton group. The wartime roster reports T/5 rather than the printed T-4. This does not identify a building, employer or precise earlier duties.",
          "Check dated earlier workplace, first posting and grade chronology.",("groups",)),
    25:("Emily J Panzarino",None,ARCHIVE,2,U,ARCHIVE,
        "The original Panzarino and J remain. Similar surname, other middle initials and later namesakes do not supply a signed wartime bridge.",
        "Request signed full name, agency status and earlier employer.",()),
    PAONE:("William E Paone","Cpl",ARCHIVE,2,H,TEMPORAL,
           "The nonshared protected match retains P/ONE WILLIAM E as an apparent Army source corruption, not a replacement spelling. The dated July 1943 card records a railroad switchman group, without identifying a railroad.",
           "Verify signed Army and OSS appointment dates and the name of any railroad employer.",()),
    27:("Fillipo Papa",None,ARCHIVE,2,U,ARCHIVE,
        "The given-name cell reads Fillipo, not Filippo. The suggested one-L variant lacks a signed wartime bridge.",
        "Recover complete name, nationality and prior duty or work; retain the printed spelling.",()),
    28:("Constantine Papadopoulos","SP 1/c",ARCHIVE,19,AMB,IDENTITY,
        "The Ritchie Museum identifies a same-name OSS radio operator; it does not supply the naval grade or reference linking him to this SP 1/c. The padded Army check is empty and cannot resolve a Navy filing.",
        "Check the original Navy muster and communications assignment. Do not adopt the museum's alias without an independent identifier.",
        ("ritchie-radio",)),
    29:("Thomas L Papadopoulos","Cpl",ARCHIVE,2,U,ARCHIVE,
        "The exact protected Army comparison is empty. A common name and corporal grade do not establish either the radio-operator biography or the earlier Greek Battalion.",
        "Compare signed branch, date and two independent identifiers before assigning work.",()),
    PAPAGE:("Athanasios A Papageorgiou","Pvt",ARCHIVE,2,H,TEMPORAL,
            "The nonshared protected record gives compatible A A initials, January 1943 Army entry and stock clerks. The exact written forename and employer are not supplied in the Army card.",
            "Find the original full given name and named business; date the first OSS posting.",()),
    PAPAJ:("John N Papajani","Lt",ARCHIVE,2,H,TEMPORAL,
           "A 1945 organizational report names the Seattle Navy lieutenant (junior grade) in the wartime Balkan service; the 1961 Ahepan expressly links the same Seattle leader and Washington graduate to OSS. The university roster gives 1934–1935 study. The later insurance business is undated for the relevant period and the printed N and 'also AS' are preserved.",
           "Check the signed officer reference and dated Navy-to-OSS orders, and use a contemporary directory for any earlier civilian work.",
           ("uw-roster","ahepa45","ahepa61","wa-senate")),
    PAPALE:("Frank M Papale Jr.","T-5",ARCHIVE,2,H,TEMPORAL,
            "The nonshared protected match agrees on surname, initials and Jr. The December 1942 record is reserve entry, not dated active duty; the card does not establish an employer.",
            "Request activation and transfer orders and earlier signed work statement.",()),
    PAPANU:("Nicholas D Papanu","T-5",ARCHIVE,2,H,TEMPORAL,
            "The nonshared Army field reaches Papapanu and the same initials, supported by the separately documented roster variant, not by silent correction. October 1942 entry records sales clerks. The roster reference transposition and qualified Greek Battalion route remain separate from this card.",
            "Verify the signed spelling, both historical references, earlier shop and earliest OSS order.",("greek-roster",)),
    34:("George J Papastrat","Sgt",ARCHIVE,2,CONF,TEMPORAL,
        "The exact protected Army record and declassified wartime roster agree. The November 1942 card reports machine-shop or related work; the surname alone does not link contemporary Papastrat business listings.",
        "Identify the named workplace and initial orders; the Greek Battalion pathway remains qualified.",("greek-roster",)),
    35:("James Papavassiliou",None,ARCHIVE,2,CONF,TEMPORAL,
        "Exact protected Army match and distinctive wartime roster identity. The January 1943 card names the construction/maintenance painter group, not an employer, business ownership or precise job.",
        "Find the named earlier workplace and individual Army-to-OSS orders.",("greek-roster",)),
    PAPAY:("Spiridon Papayiannakis","T-5",ARCHIVE,2,CONF,TEMPORAL,
           "The exact Army bulk comparison is empty, but the separately matched wartime roster gives Spiridon B. Papayannakis. A memorial biography of that T/5 dates induction to April 1943; it does not give a signed initial assignment or earlier work.",
           "Obtain original induction and first posting orders, and identify earlier civilian work.",("greek-roster","papay-memorial")),
    PAPAZ:("George Papazoglou","Capt",ARCHIVE,2,CONF,TEMPORAL,
           "The May 1944 OSS board interview has the same protected officer reference as the index. It dates January 1938 Army entry, November 24, 1942 commissioning and October 8, 1943 OSS assignment and identifies him as Regular Army infantry. It does not identify a specific preceding battalion.",
           "Obtain the individual prior unit order and the captain promotion; do not transfer a cohort-level 122nd Battalion pathway to his personal chronology.",
           ("greek-roster","papaz-board","papaz-board2")),
    38:("Arthur A Pape","Pfc",CS,4,CF,CS,
        "The protected field appears under separately indexed Pape, Paper and Pope. The Army comparison is empty for this repeated field. No spelling, role or affiliation is assigned across them.",
        "Pull all three original jackets before resolving the cross-reference.",("paper-index","pope-index")),
    39:("Frederick D Pape","Cpl",ARCHIVE,2,H,TEMPORAL,
        "The exact nonshared Army card records August 1942 entry and a gardener/groundskeeper group. A differently initialed RAF namesake does not identify an employer.",
        "Find named grounds, employer and earlier unit from signed records.",()),
    40:("Pearl S Pape","P-2",ARCHIVE,2,U,ARCHIVE,
        "The initial and P-2 grade are legible. Same-surname records with a different middle name or no agency bridge do not establish this civilian's earlier work.",
        "Check the signed middle name, earliest civilian appointment and preceding organization.",()),
    41:("Raymond H Pape",None,ARCHIVE,2,U,ARCHIVE,
        "This is an ungraded H filing; nearby Frederick's nonshared Army card cannot be applied. A same-name lead without contemporary service corroboration is insufficient.",
        "Find full signature, branch or civilian role, and one more independent identifier.",()),
    42:("Carl J Papenfuss",None,ARCHIVE,2,H,TEMPORAL,
        "The exact nonshared Army reserve card gives October 1942 reserve entry and an inspectors category not elsewhere classified. This supplies no employer, inspection field or active-duty date.",
        "Find the named prior employer and reserve activation and OSS assignment orders.",()),
    43:("Arthur A Paper",None,CS,2,CF,CS,
        "Paper is printed, not Pape. The same protected field appears in the Pape and Pope filings; it has no matching Army bulk record.",
        "Compare the three signed original folders before treating any as a variant.",("pape-index","pope-index")),
    44:("Edward M Papierski","Sgt",ARCHIVE,2,AMB,IDENTITY,
        "The exact Army comparison is empty. Later same-name sources do not establish his wartime occupational chronology or expand 'also AS'.",
        "Request the complete cross-reference, signed earlier appointment and dates.",()),
}

# Codebook labels preserve the grouping, not an exact trade or employer.
M = "name_agrees"
X = "name_conflict"
MATCHES = {
    PANZ:(M,"191042","284","enlistment"),
    PAONE:(X,"150743","744","enlistment"),
    PAPAGE:(X,"200143","138","enlistment"),
    PAPALE:(M,"011242","091","enlisted_reserve_corps"),
    PAPANU:(X,"081042","170","enlistment"),
    34:(M,"111142","678","enlistment"),
    35:(M,"210143","727","enlistment"),
    39:(M,"200842","340","enlistment"),
    42:(M,"131042","776","enlisted_reserve_corps"),
}
PADDED, EMPTY, SHARED = {28,PAPAZ}, {21,29,PAPAY,44}, {38,43}
NOTES = {PAPAJ:"also AS",44:"also AS"}
LABELS = {
    PANZ:("Janitors and sextons",172), PAONE:("Railroad switchmen",174),
    PAPAGE:("Stock clerks",171), PAPANU:("Sales clerks",171),
    34:("Machine-shop or related work, not elsewhere classified",174),
    35:("Painters, construction and maintenance",174),
    39:("Gardeners and groundskeepers",172), 42:("Inspectors, not elsewhere classified",175),
}


def validate(db,archive):
    rows=list(db.execute("""SELECT source_row_number,rank_raw,archive_location,notes_raw
                            FROM source_records WHERE source_page=356 AND box_number=583"""))
    if {r[0] for r in rows}!=set(range(12,45)) or {r[0] for r in rows if PAGE*100+r[0] not in PREVIOUS}!=CASES.keys():
        raise ValueError("Recheck Box 583 coverage.")
    if any(r[1:]!=(CASES[r[0]][1],LOC,NOTES.get(r[0])) for r in rows if r[0] in CASES):
        raise ValueError("Recheck printed grades, notes and routing.")
    conflict=db.execute("""SELECT count(DISTINCT r.serial_number_normalized),count(DISTINCT l.person_id)
                           FROM source_records r JOIN person_source_links l USING(source_record_id)
                           WHERE r.source_page*100+r.source_row_number IN (35638,35643,37327)""").fetchone()
    if conflict!=(1,3):
        raise ValueError("Recheck three separate conflict filings.")
    comps={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"] if r["row"] in CASES}
    if comps.keys()!=MATCHES.keys()|PADDED|SHARED|EMPTY:
        raise ValueError("Recheck eligible protected fields.")
    for k,r in comps.items():
        values=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
                for m in r["matches"]]
        if (r["shared_identifier"]!=(k in SHARED) or
                r["comparison_basis"]!=("seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit") or
                values!=([MATCHES[k]] if k in MATCHES else [])):
            raise ValueError(f"Recheck Army evidence for p. 356, row {k}.")


def findings(k):
    if k==PANT:
        return [result("white","White & Case","Lawyer","employment","high",A,
                       "December 1928 exchange with the Paris office; Alsop's 1935 letter names affiliation in the 1934 bar work",
                       "documented_prewar",
                       "The 1928 legal exchange and Reese D. Alsop's account of the bar group name Guido Pantaleoni with White & Case before he co-founded Reavis & Pantaleoni.",
                       "The contemporary sources establish earlier firm practice, not his exact start, continuous office location, partner status or the immediate predecessor to OSS.",
                       ("swan","alsop"),("pantaleoni-firm",),field="named")]
    if k==PAPAJ:
        return [
            result("uw","University of Washington","University student","student","high",B,
                   "Listed on 1934–1935 university varsity rosters; exact enrollment dates unknown","documented_prewar",
                   "The University of Washington rosters name John Papajani in 1934–1935, and the Washington legislative biography and Ahepan identify the same person as a graduate.",
                   "The dated university records establish an earlier student affiliation, not pay, coaching work or uninterrupted attendance.",
                   ("uw-roster","wa-senate"),("ahepa45","ahepa61"),start="1934",end="1935",location=("Seattle","Washington","United States")),
            result("navy","U.S. Navy","Naval officer","military_assignment","medium",C,
                   "Wartime Navy service before the Balkan assignment; entry and detailed transfer orders not verified",
                   "documented_prewar",
                   "The 1945 Ahepan names Lt. (j.g.) John Papajani in naval service and recounts his later volunteering for the wartime Balkan assignment.",
                   "This establishes the broad pathway, not the earlier station or the exact personnel transfer. The insurance agency appears only in later evidence.",
                   ("ahepa45","wa-senate"),("ahepa61",)),
        ]
    if k==PAPAZ:
        return [result("army","Regular Army, Infantry","Regular Army infantry officer before OSS assignment",
                       "military_assignment","confirmed",A,
                       "Entered January 1938; commissioned November 24, 1942; OSS assignment dated October 8, 1943",
                       "strongly_date_bounded",
                       "His May 1944 OSS board interview identifies Regular Army service, a November 1942 infantry commission and the October 1943 OSS assignment.",
                       "The broad military predecessor is established. The interview does not identify the specific immediately prior unit.",
                       ("papaz-board","papaz-board2"),("greek-roster",),start="1942-11-24",end="1943-10-08",immediate=True)]
    if k==PAPAY:
        return [result("army","U.S. Army","Army induction","military_assignment","medium",C,
                       "Induction reported April 15, 1943; first assignment not documented","temporal_relation_uncertain",
                       "The memorial biography dates Technician Fifth Grade Spiridon B. Papayannakis’s induction to April 15, 1943.",
                       "The wartime roster supports identity and rank, not the induction date or the first OSS transfer.",
                       ("papay-memorial",),("greek-roster",),start="1943-04-15")]
    if k not in MATCHES:
        return []
    _,raw,code,layout=MATCHES[k]
    day=historical_entry_date(raw)
    title="Army Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "U.S. Army enlistment"
    timing=("This is reserve entry, not active duty or evidence of immediate transfer."
            if layout=="enlisted_reserve_corps" else
            "This is the recorded Army entry, not the first OSS date or proof of a direct unit transfer.")
    extra=("greek-roster",) if k in {PAPANU,34,35} else ("groups",) if k==PANZ else ()
    roles=[result("army","U.S. Army",title,"military_assignment","medium",A,
                  f"Recorded {day}; initial OSS assignment unknown","temporal_relation_uncertain",
                  f"The nonshared compatible Army record dates {title.lower()} to {day}.",
                  timing,("army-data","tech"),("timeline",*extra),start=day)]
    if k in LABELS:
        label,im=LABELS[k]
        roles.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                            f"Civilian category recorded at Army entry on {day}","temporal_relation_uncertain",
                            f"The Army card records civilian category {code}: {label.lower()}.",
                            "A category does not identify a named employer, precise individual duties or the dates of the work.",
                            ("army-data",f"code-{im}"),("tech",)))
    return roles


def sources_for(idx,army,tech,codes):
    old=json.loads(EARLIER_GREEK.read_text(encoding="utf-8"))
    roster=next(s for s in old["sources"] if s["key"]=="elia-greek-roster-b732")
    return [
        dict(index_doc(idx,P,PAGE,16,BOX),locator="Printed p. 356, reviewed Box 583 lines; protected fields withheld"),
        dict(army,key=P+"army-data",locator="Pinned Army bulk file, exact and padded comparisons; not a civilian employer list"),
        dict(tech,key=P+"tech",locator="Army card layout, date, name and civilian occupation fields"),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives",None,"Finding aid; no original personnel jacket reviewed",A),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,"National Archives",None,"Agency dates, not individual transfers",A),
        dict(roster,key=P+"greek-roster"),
        dict(index_doc(idx,P,PAGE,15,BOX),key=P+"anthony-index"),
        dict(index_doc(idx,P,PAGE,38,BOX),key=P+"pape-index"),
        dict(index_doc(idx,P,PAGE,43,BOX),key=P+"paper-index"),
        dict(index_doc(idx,P,373,27,612),key=P+"pope-index",locator="Printed p. 373, row 27; Box 612; conflicting Arthur A Pope filing"),
        dict(source(P+"swan",SWAN,"Estate of Swan v. Commissioner of Internal Revenue","United States Tax Court",
                    "United States Tax Court reports, opinion reproduced by CaseMine","1955-08-03",
                    "24 T.C. 829, reproduced letter of December 14, 1928 from H. Mannix to Guido Pantaleoni, White & Case",A),
             archival_identifier="24 T.C. 829; docket 44690"),
        source(P+"alsop","https://fileserver-az.core.ac.uk/download/pdf/236355816.pdf#page=23",
               "Reese D. Alsop letter of March 15, 1935, reproduced by Adam D. Glassman","Reese D. Alsop",
               "Buffalo Women’s Law Journal","2003","Vol. 12, Article 9, note 98; names Pantaleoni at White & Case in the 1934 bar work",C),
        source(P+"pantaleoni-firm","https://s3images.coroflot.com/user_files/individual_files/568538_R3mJPgWJjkTl8f_ULBZs4LOif.pdf#page=14",
               "After Words: Guido Pantaleoni","Anthony Pantaleoni","Reavis & McGrath","2004-07",
               "Heroes of Past Wars account; distinction between an offer of partnership and documented firm practice",B),
        source(P+"pantelias-register","https://interment.net/data/us/va/winchester/winchnat/index_nr.htm",
               "Winchester National Cemetery register transcription, N–R",None,"Interment.net",None,
               "Nicholas G. Pantelias entry; identity lead only, not earlier assignment","D_correlative_or_secondary"),
        source(P+"groups","https://ossog.info/personnel.html","OSS Operational Groups personnel",None,
               "OSS Operational Groups historical roster",None,"Neal M. Panzarella, rank context rather than earlier occupation",C),
        source(P+"ritchie-radio","https://www.ritchiemuseum.org/post/costa-g-couvaras-a-greek-patriot",
               "Costa G. Couvaras: A Greek Patriot",None,"Ritchie History Museum",None,
               "Constantine Papadopoulos as radio operator; unlinked to the naval filing",B),
        source(P+"uw-roster","https://s3.us-east-2.amazonaws.com/sidearm.nextgen.sites/washington.sidearmsports.com/documents/2020/3/13/1931_1940_UW_FB_Rosters.pdf#page=6",
               "University of Washington varsity football rosters, 1931–1940","University of Washington Athletics",
               "University of Washington",None,"PDF images 5–6, John Papajani on the 1934 and 1935 teams",B),
        source(P+"ahepa45",AHEPA45,"The Ahepan: They Are Back from the Wars",None,"Order of AHEPA","1945-07",
               "July–August 1945, p. 19; Seattle lieutenant (junior grade) and wartime Balkan volunteering",C),
        source(P+"ahepa61",AHEPA61,"The Ahepan: Papajani and Chatalas elected to Washington State Legislature",None,
               "Order of AHEPA","1961-01","Printed p. 12; Washington graduate, named OSS service and postwar insurance work",C),
        source(P+"wa-senate","https://leg.wa.gov/media/01qnlcbm/37th-session-1961.pdf#page=16",
               "1961 Washington State legislative manual: Senate biographies","Washington State Legislature",
               "Washington State Legislature","1961","Printed p. 14; University of Washington graduate and retired Navy Reserve",A),
        source(P+"papay-memorial","https://uswarmemorials.org/html/people_details.php?PeopleID=24774",
               "Papayannakis, Sipridon B.: memorial reference",None,"American War Memorials Overseas",None,
               "Biographical paragraph reports induction date; wartime roster corroborates only identity and rank",C),
        dict(source(P+"papaz-board",BOARD+"#page=64","OSS Board proceedings: George Papazoglou, item CIV","Office of Strategic Services",
                    "Hoover Institution Library & Archives","1944-05-17",
                    "Printed p. 65, item CIV; Army entry, commission and OSS assignment; protected field withheld",A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9; Hoover digital media 331573"),
        dict(source(P+"papaz-board2",BOARD+"#page=65","OSS Board proceedings: item CIV continued","Office of Strategic Services",
                    "Hoover Institution Library & Archives","1944-05-17","Printed p. 66; Regular Army context",A),
             archival_identifier="HIA-GOODFELLOW-4-A-9-9-9; Hoover digital media 331573"),
        *[dict(codes,key=P+f"code-{im}",stable_url=codes["stable_url"]+f"#page={im}",
               locator=f"Army civilian occupation groups, PDF image {im}") for im in sorted({a[1] for a in LABELS.values()})],
    ]


def narrow_prior_battalion_claim(part):
    """Keep the older cohort inference as a private lead, not a second immediate role."""
    prior=json.loads(EARLIER_GREEK.read_text(encoding="utf-8"))
    aff=next(a for a in prior["affiliations"] if a["key"]==PAPAZ_AF)
    claim=next(c for c in prior["claims"] if c.get("affiliation_key")==PAPAZ_AF)
    orgkey=aff["organization_key"]
    part["organizations"].append(next(o for o in prior["organizations"] if o["key"]==orgkey))
    keys={s["source_key"] for s in claim["sources"]}
    part["sources"].extend(s for s in prior["sources"] if s["key"] in keys)
    reason="The matched board interview names the Regular Army and gives the OSS date, but gives no individual prior 122nd Battalion assignment."
    part["affiliations"].append(dict(aff,immediate_pre_oss=False,pre_oss_temporal_basis="temporal_relation_uncertain",
                                   claim_confidence="low",publication_status="withheld_low_confidence",research_notes=reason))
    part["claims"].append(dict(claim,claim_type="other_pre_oss_affiliation",
                              claim_text="The 122nd Infantry Battalion remains a cohort-level lead, not an established individual transfer.",
                              evidence_paraphrase=reason,claim_confidence="low",publication_status="withheld_low_confidence",
                              temporal_assessment=reason,sources=claim["sources"]+[dict(source_key=P+"papaz-board",support_type="context_only")]))


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate(db,archive)
    idx,army,tech,codes=official()
    orgs=[existing_org(db,P+key,oid) for key,oid in (
        ("army",ARMY_ID),("white","ccc79786-b594-55ee-9191-975d8d26b4b3"),
        ("uw","594f9bda-f97b-5210-9d92-b622487fbf34"),("navy","3960fa8e-a551-56cf-8305-b2b9e4961b9d"),
    )]
    cases={k:(v[0],BOX,v[2],v[3],v[4],v[5],None,v[6],f"Box {BOX}, {LOC}: {v[7]}",("army-data","hq",*v[8]),findings(k))
           for k,v in CASES.items()}
    part=assemble(db,started,completed,sources_for(idx,army,tech,codes),orgs,cases,page=PAGE,prefix=P,
                  reviewer="Before OSS: Box 583 documentary closeout")
    part["bundle_version"]="b1319-box583-closeout-v1"
    for s in part["sources"]:
        s["access_date"]=DATE
    for a in part["research_attempts"]:
        v=CASES[int(a["key"].rsplit("-",1)[-1])]
        a.update(query_text=f"{v[0]}: original grade and routing, eligible protected comparison and individually cited records as applicable.",
                 query_variant_type="box583_closeout",research_notes=v[6],rejection_reasons=v[6])
    by_pid={a["person_id"]:int(a["key"].rsplit("-",1)[-1]) for a in part["research_attempts"]}
    for u in part["person_updates"]:
        prior,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        if prior in {"low","high","critical"}:
            u["archival_review_priority"]=prior
        if by_pid[u["person_id"]]==PAPAJ:
            u.update(personnel_category="commissioned_naval_officer",commissioned_officer=True)
    narrow_prior_battalion_claim(part)
    return part


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--database",type=Path,required=True)
    p.add_argument("--army-zip",type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    args=p.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
