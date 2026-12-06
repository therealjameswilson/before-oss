"""Record Box 684 evidence, preserving overlapping appointments and unlinked Army names."""

import argparse
from contextlib import closing
import csv
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle, _stable_id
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

DATE, BOX, P = "2026-12-06", 684, "b1420-box684-"
OUT = ROOT / f"research/evidence-box684-closeout_batch-1420_{DATE}.json"
DECISIONS = ROOT / f"research/box684-review-decisions_batch-1420_{DATE}.csv"
REVIEWER = "Before OSS: Box 684 documentary review"
H, U, X = "high_confidence", "unresolved", "conflicting"
ID, OCC, VER, CON = "needs_identity_review", "occupation_only_found", "verified_employer_found", "conflicting_sources"
EARLIER = "documented_prewar_employer_found"
SCHLEY = ("NARA's director-office inventory and the official Marine Corps history link Reeve Schley Jr. to the captain's filing. "
          "A family death notice places his earlier Cavalry service at Fort Riley; it supplies neither his exact enlistment year "
          "nor a direct Fort Riley-to-OSS order. The New Jersey Historical Society describes the banker as Reeve Schley Sr.")
SCHMAHL = ("The University of Michigan's Hiss collection subject notes point to the initialized name and wartime personal-history and appointment statements. "
           "Salant describes a 1941 reference to Schmahl as an Army Military Intelligence translator. The form is not independently "
           "reconciled to the unnumbered literal Army lead; a later investigative career does not establish a pre-OSS job.")
BERN = ("University of Chicago and Library of Congress finding aids name Bernadotte Everly Schmitt, his Chicago faculty appointments "
        "and his 1943–45 OSS service. Chicago describes temporary teaching in 1924 and the Library of Congress begins the regular "
        "professorship in 1925. Both report retirement in 1946; neither documents an immediate transfer out of the university.")

# Name, rank, prior disposition/count, identity, new disposition, sources, verified aliases, evidence and next step.
ROWS = {
 (412,43):("Reeve Schley","CAPT",ARCHIVE,5,H,TEMPORAL,("donovan","usmc","family","schley-sr"),None,SCHLEY,
    "Find Fort Riley duty dates and the direct OSS transfer; do not apply the father's work history."),
 (412,44):("Herbert W Schlickenmaie","S/SGT",ARCHIVE,5,H,TEMPORAL,(),["H. W. Schlickenmaier","Herbert W. Schlickenmaier"],
    "The unique full Army field links the abbreviated H. W. Schlickenmaier card to the printed Herbert W. Schlickenmaie. December 1942 intake records the waiters and waitresses category, not a restaurant or first assignment.",
    "Find the signed surname, named establishment and first military posting."),
 (412,45):("Frederick C Schlien","S/SGT",CON,5,X,CON,(),None,
    "The full protected field selects a materially different initialized name. The literal check does not resolve the mismatch; Box 683's Schlein is a separate filing.",
    "Compare signed names and full fields from both jackets. Withhold the contradictory card's data."),
 (412,46):("Claymer Schluter","",ARCHIVE,5,H,ARCHIVE,("cia",),None,
    "A later CIA memorandum identifies the distinctive exact name in wartime and successor-service context. It does not establish a dated pre-OSS posting or civilian employer.",
    "Read the entry orders and dated earlier work history; do not move the Germany or successor-service context backward."),
 (413,1):("William H Schmagel","SGT",ARCHIVE,3,H,TEMPORAL,("schmagel-obit",),None,
    "The family's account gives Signal Corps training then Air Corps instructional duty before OSS. The full-field check missed; the existing sourced sequence remains qualified, without an exact transfer date or named civilian employer.",
    "Find Army school and posting orders or a contemporary directory with a named employer."),
 (413,2):("Horace W Schmahl","PVT",ARCHIVE,3,H,TEMPORAL,("mich","salant","nyu"),None,SCHMAHL,
    "Request the appointment documents and reconcile 1941 translating, the Justice Department contract and active-duty timing. Do not expand the index note."),
 (413,3):("George P Schmaling","",ARCHIVE,3,U,ID,(),None,
    "The unnumbered filing has one literal Army reserve lead but no independent link to the indexed person.",
    "Find a signed full service field, locality or earlier posting before attributing the literal record."),
 (413,4):("Alexander P Schmalz","SGT",ARCHIVE,3,H,TEMPORAL,(),None,
    "The exact name and nonshared protected field select an Army Enlisted Reserve Corps entry in September 1942; the uninformative occupation field is not a job.",
    "Find activation orders and an independently named civilian employer."),
 (413,5):("Alice H Schmid","CAF-5",ARCHIVE,3,U,ARCHIVE,(),None,
    "The exact initialized name and civilian grade do not identify an employing department; the bounded literal check returned no card.",
    "Find the signed federal appointment and earlier post with dates."),
 (413,6):("Joseph L Schmid","T 5",ARCHIVE,3,H,TEMPORAL,(),["Joseph L. Schmid Jr."],
    "The nonshared complete field identifies a matching initialized Army name with Jr., February 1943 intake and a lithographers category. It does not identify a printer.",
    "Find the signed surname and suffix, named printing employer and earliest dated military orders."),
 (413,7):("Robert C Schmid","2nd Lt",ARCHIVE,3,U,ID,(),None,
    "The shorter padded check misses and two literal Army leads lack a bridge to this lieutenant. Different surname, grade and filing keep the Robert C. Schmidt civilian line separate.",
    "Compare the signed commission and two leads; do not combine with Robert C. Schmidt."),
 (413,8):("Adolph W Schmidt","LT COL",VER,4,H,VER,("reagan","princeton"),["Adolph William Schmidt"],
    "The biographical directory names the bank career and Army dates, agrees on rank and OSS work, and dates an earlier Harvard business degree. "
    "The class memorial confirms his degree and identity, but mislabels the world war and is not used to date his service.",
    "Find 1942 duty and OSS transfer orders, optionally the banking directory with an exact job title."),
 (413,9):("Dorothy K Schmidt","P-2",ARCHIVE,3,U,ARCHIVE,(),None,
    "No independent record corroborates this civilian-grade appointment; other Dorothy Schmidt directory candidates are not linked.",
    "Find a signed appointment and a second identifier before assigning earlier work."),
 (413,10):("Edward C Schmidt","PFC",ARCHIVE,3,U,ID,(),None,
    "The exact field misses and ten literal Army candidates have no independently established bridge. The old wrong-initial newspaper hit remains excluded.",
    "Check the signed service field and first unit; do not choose by name alone."),
 (413,11):("Edwin Schmidt","S/SGT",ARCHIVE,3,H,OCC,(),None,
    "Only the nonshared exact field resolves three literal leads, to December 1941 Army intake and a category combining artists, sculptors and teachers of art. It cannot distinguish his actual role.",
    "Identify which art role was his and find the name of a workplace or evidence of self-employment."),
 (413,12):("Erich F Schmidt","",ARCHIVE,3,U,ID,(),None,
    "Two literal Army leads lack an exact field and a prior newspaper OCR endpoint was inaccessible. The printed 'Consulta' remains unexpanded.",
    "Request the original jacket and independent posting or workplace; do not infer the note's missing letters."),
 (413,13):("Erling P Schmidt","S/SGT",ARCHIVE,3,H,TEMPORAL,(),None,
    "Exact initialized name and field select a November 1942 Army intake and sales agents excluding consumer sales category. No company or specialty is established.",
    "Find the brokerage or business only if named; obtain the original military assignment."),
 (413,14):("Ervin W Schmidt","CAF-9",ARCHIVE,3,U,ARCHIVE,(),None,
    "The CAF-9 grade and initialized name do not bridge to a dated civilian government appointment.",
    "Request signed papers and a corroborating pre-OSS job record."),
 (413,15):("Eugene V Schmidt","PVT",ARCHIVE,3,H,TEMPORAL,(),None,
    "Only the complete field selects the July 1944 card out of two initialized candidates. The earlier literal candidate's occupation does not belong to this match.",
    "Find the signed first posting and civilian work. Do not use the other card's occupation."),
 (413,16):("Everett G Schmidt","T 5",ARCHIVE,3,H,TEMPORAL,(),None,
    "The exact name and field select December 1942 Army intake and a draftsmen category. Neither a drafting firm nor exact OSS assignment is specified.",
    "Find a dated drafting employer and first wartime posting."),
 (413,17):("Frank Schmidt","PFC",ARCHIVE,3,H,TEMPORAL,(),None,
    "The nonshared full field, not the common name, selects one of nine literal Army leads: the February 1943 intake with no usable civilian category.",
    "Find a dated civilian employer and unit; do not borrow dates or occupations from any of the eight other leads."),
 (413,18):("George Schmidt","",ARCHIVE,3,U,ID,(),None,
    "Twelve literal Army leads and no protected field leave this common name unresolved. A prior source timeout is not a negative finding.",
    "Require signed paperwork and an independent identity clue, such as locality plus duty, before linking."),
 (413,19):("Jack C Schmidt","PFC",ARCHIVE,4,H,OCC,(),None,
    "The nonshared complete field and given name with surname select an Army card omitting C. September 1940 intake records the general farm-hands category, not a particular farm or owner.",
    "Find the signed full name and dated farm work; reject the postwar Jack D. namesake."),
 (413,20):("Oswald A Schmidt","P-4",ARCHIVE,3,U,ID,(),None,
    "The singular literal Army card does not explain the unnumbered P-4 filing and has no corroborating published identifier.",
    "Find the actual civilian appointment and a dated earlier employer; do not classify from the Army lead."),
 (413,21):("Robert C Schmidt","P-3",ARCHIVE,3,U,ID,(),None,
    "The shorter padded comparison misses; sixteen literal Army leads do not resolve this civilian grade or connect it to lieutenant Robert C. Schmid.",
    "Find the signed civilian personnel card and independent department or role."),
 (413,22):("Robert E Schmidt","SGT",ARCHIVE,3,U,ID,(),None,
    "The complete field misses. Twenty-eight literal leads and previously rejected wrong-initial notices do not distinguish the sergeant.",
    "Verify original service field and grade before selecting a matching posting."),
 (413,23):("William J Schmidt","PVT",ARCHIVE,3,U,ID,(),None,
    "The complete field misses and thirty-six literal leads do not distinguish this private. Previously rejected postwar or wrong-initial notices remain unlinked.",
    "Find a signed field and first posting, then a dated named civilian employer."),
 (413,24):("Bernadotte E Schmitt","P-8",VER,1,H,EARLIER,("chicago","loc-schmitt","aha"),["Bernadotte Everly Schmitt"],BERN,
    "Find wartime leave, university payroll, journal contract, and the original OSS appointment; the concurrent roles do not establish the immediate predecessor."),
 (413,25):("Charles R Schmitt","SGT",ARCHIVE,1,H,OCC,(),None,
    "The nonshared complete field selects the April 1941 Army intake over other initialized candidates. A residual nonprocess manufacturing category names no product, plant, or exact job.",
    "Find the named plant and civilian job in an independently dated record."),
 (413,26):("Dorothy H Schmitt","",ARCHIVE,1,U,ARCHIVE,(),None,
    "Neither the unnumbered filing nor a bounded exact-name check provides an identity bridge to other Dorothy Schmitt records.",
    "Find a signed full name and first employing agency; do not treat similar Schmidt spellings as established aliases."),
 (413,27):("Irving Schmitt","SGT",ARCHIVE,1,H,TEMPORAL,(),None,
    "The exact unshared field and name select November 1942 intake and a salespersons category without a company.",
    "Consult signed wartime orders and a dated work-history statement for the named employer."),
}
CARDS = {
 (412,44):("name_conflict","141242","227",ENTRY),(412,45):("name_conflict","011042","693",ENTRY),
 (413,4):("name_agrees","010942","992",RES),(413,6):("name_agrees","080243","446",ENTRY),
 (413,11):("name_agrees","151241","004",ENTRY),(413,13):("name_agrees","191142","185",ENTRY),
 (413,15):("name_agrees","080744","992",ENTRY),(413,16):("name_agrees","211242","048",ENTRY),
 (413,17):("name_agrees","260243","992",ENTRY),(413,19):("surname_given_only","160940","316",ENTRY),
 (413,25):("name_agrees","180441","965",ENTRY),(413,27):("name_agrees","091142","175",ENTRY),
}
FULL_MISSES = {(412,43),(413,1),(413,10),(413,22),(413,23)}
SHORT_MISSES = {(413,7),(413,21)}
LITERAL = {2:1,3:1,4:1,7:2,10:10,11:3,12:2,13:1,15:2,16:1,17:9,18:12,20:1,21:16,22:28,23:36,25:3,27:1}
CODES = {
 (412,44):(172,"Waiters and waitresses, except private family"),
 (413,6):(173,"Lithographers"),(413,11):(170,"Artists, sculptors, and teachers of art"),
 (413,13):(172,"Salesmen and sales agents, except to consumers"),(413,16):(171,"Draftsmen"),
 (413,19):(172,"Farm hands, general farms"),(413,25):(174,"Nonprocess occupations in manufacturing, not elsewhere classified"),
 (413,27):(171,"Salespersons"),
}
ARMY_ROLES = set(CARDS)-{(412,45)}
PRINTED_NOTES = {(413,2):"ASN is n",(413,12):"Consulta"}
SUPERSEDED = "last-civilian-bernadotte-schmitt-chicago-b847"


def verify(db, archive):
    printed=db.execute("""SELECT source_page,source_row_number,display_name,coalesce(rank_raw,''),
      coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert printed==[(*k,*v[:2],PRINTED_NOTES.get(k,""),"230/86/40/02") for k,v in ROWS.items()]
    ids,review=plan(db,412,413,True)
    selected={k:(v["page"],v["row"]) for k,v in review.items() if (v["page"],v["row"]) in ROWS}
    assert set(selected.values())==set(CARDS)|FULL_MISSES|SHORT_MISSES
    assert all(not review[k]["shared_identifier"] and review[k]["comparison_basis"]==
               ("seven_digit_zero_padded_lead" if coord in SHORT_MISSES else "exact_eight_digit") for k,coord in selected.items())
    found={}
    variants={(412,44):("SCHLICKENMAIER","H","W"),(413,6):("SCHMID","JOSEPH","L","JR"),(413,19):("SCHMIDT","JACK")}
    for card in _verified_scan(archive,ids,ARMY_BULK_SHA256)[0]:
        if coord:=selected.get((card.source_record_id,card.person_id)):
            assert coord not in found
            found[coord]=(card.alignment,card.entry_date_code,card.occupation_code,card.card_layout)
            if coord in variants:
                assert tuple(_tokens(card.army_name))==variants[coord]
    assert found==CARDS
    queried=db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,suffix,
        coalesce(serial_number_normalized,'') FROM source_records WHERE box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    probes={}
    for offset in range(0,len(queried),14):
        probes.update(scan_name_leads_bounded(archive,{f"{p}:{r}":NameProbe(tuple(_tokens(" ".join(filter(None,(s,f,m,x))))),v,True)
             for p,r,s,f,m,x,v in queried[offset:offset+14]}))
    assert not any(v.saturated for v in probes.values())
    assert {k:len(v.leads) for k,v in probes.items() if v.leads}=={f"413:{r}":n for r,n in LITERAL.items()}
    for r in (4,11,13,15,16,17,25,27):
        match, = (lead for lead in probes[f"413:{r}"].leads if lead.digit_differences==0)
        assert match.entry_code == CARDS[(413,r)][1]


def bibliography(p,page,b845,b846,b847):
    idx,army,tech,code=official()
    bounds={412:"43–46",413:"1–27"}
    docs=[
        dict(index_doc(idx,p,page,min(r for pg,r in ROWS if pg==page),BOX),
             locator=f"Printed p. {page}, rows {bounds[page]}; Box 684 at 230/86/40/02"),
        dict(army,key=p+"army",locator="Box 684 protected-field and bounded literal-name comparisons"),
        dict(tech,key=p+"tech",locator="Army enlistment and reserve card layout; civilian category is not an employer"),
    ]
    def old(new,key,bundle):
        item,=(d for d in bundle["sources"] if d["key"]==key)
        docs.append(dict(item,key=p+new))
    if page==412:
        for new,key in (("donovan","nara-donovan-schley-b845"),("usmc","usmc-germinal-schley-b845"),
                        ("family","nyt-schley-family-b845"),("cia","cia-schluter-b845")):
            old(new,key,b845)
        docs.append(source(p+"schley-sr","https://jerseyhistory.org/manuscript-group-787-reeve-schley-sr-1881-1969-banker-lawyer-autograph-collection-1670-1969/",
            "Manuscript Group 787: Reeve Schley, Sr.","New Jersey Historical Society","New Jersey Historical Society",None,
            "Collection description; the banker and lawyer is identified as Sr., not the wartime captain",B))
    else:
        for new,key in (("schmagel-obit","obituary-schmagel-b846"),("mich","umich-schmahl-b846"),("reagan","reagan-adolph-schmidt-b846")):
            old(new,key,b846)
        old("chicago","uchicago-schmitt-b847",b847)
        docs.extend([
          source(p+"salant","https://www.tandfonline.com/doi/full/10.1080/02684527.2026.2627196",
            "Venona and Alger Hiss: a follow-up","Stephen W. Salant","Intelligence and National Security","2026-02-19",
            "Section responding to Schmahl evidence, notes 75–76; refers to Vollmer's 1941 translator reference and the later personnel statement",C),
          source(p+"nyu","https://findingaids.library.nyu.edu/tamwag/tam_190/all/",
            "John Lowenthal Papers","Tamiment Library and Robert F. Wagner Labor Archives","New York University",None,
            "TAM.190, Box 11, Folder 11 (Horace Schmahl material from 1941–52 and later); finding aid, not a payroll record",B),
          source(p+"princeton","https://www.princeton.edu/~paw/archive_new/PAW00-01/12-0321/memorials.html",
            "Adolph William Schmidt ’26: memorial","Princeton Class of 1926","Princeton Alumni Weekly","2001-03-21",
            "Adolph William Schmidt memorial; confirms 1929 Harvard Business School degree; its war designation is not used",C),
          source(p+"loc-schmitt","https://findingaids.loc.gov/repositories/19/resources/5473",
            "Bernadotte Everly Schmitt Papers","Manuscript Division","Library of Congress",None,
            "Biographical Note; Western Reserve 1910–25, Chicago regular professorship 1925–46, journal editing and OSS",B),
          source(p+"aha","https://www.historians.org/person/bernadotte-e-schmitt/",
            "Bernadotte E. Schmitt","William H. McNeill","American Historical Association",None,
            "Memorial; Western Reserve teaching, World War I Army interruption, and first editor of the Journal of Modern History",B),
        ])
    for pg in sorted({pg for coord,(pg,_) in CODES.items() if coord[0]==page}):
        labels=", ".join(label for coord,(image,label) in CODES.items() if coord[0]==page and image==pg)
        docs.append(dict(code,key=p+f"code{pg}",stable_url=code["stable_url"]+f"#page={pg}",locator=f"PDF image {pg}: {labels}"))
    return docs


def organizations(p,page,db):
    orgs=[existing_org(db,p+"army",ARMY_ID)]
    if page==412:
        orgs.append(existing_org(db,"us-army-b845",ARMY_ID))
    if page==413:
        for key,oid in (("western","f15da6d6-8f21-5bb7-a6be-bbb70d1ec712"),
                        ("hbs","1ca6993a-4960-5d85-870f-9b70ccbe93ab"),
                        ("mi","99e612f8-78db-54ca-a372-5be5e89e18f9")):
            orgs.append(existing_org(db,p+key,oid))
        orgs.append(existing_org(db,"university-chicago-b847","f2c878b0-ee44-573d-ab30-7e4282bc85e5"))
        orgs.append(dict(key=p+"journal",canonical_name="The Journal of Modern History",historical_name="The Journal of Modern History",
            organization_type="academic journal",sector="journalism_and_media",city="Chicago",state_or_region="Illinois",
            country="United States",normalization_notes="Editorial service is documented; no separate publisher payroll or contract is inferred."))
    return orgs


def roles(page,row):
    k=page,row
    if k==(413,2):
        return [result("mi","Military Intelligence","German translator associated with Army Military Intelligence",
                "government_assignment","medium",C,"Work referenced in a 1941 document; appointment dates unknown",EARLY,
                "An archival study describes a 1941 Army Military Intelligence reference to Schmahl's German translation work.",
                "The source cites a wartime reference and a later personal-history statement. It does not show his employment terms, "
                "an active-duty start or exact unit, or the order of concurrent federal work.",("salant",),("mich","nyu"))]
    if k==(413,8):
        return [result("hbs","Harvard business school","Graduate business student","student","high",C,
                "Degree in 1929; enrollment start not established",EARLY,
                "The biographical directory and Princeton class memorial place Schmidt at Harvard for graduate business study, ending in 1929.",
                "This is education before his bank career, not university employment. The memorial's different war designation is not used for chronology.",
                ("reagan","princeton"),end="1929",location=("Boston","Massachusetts","United States"))]
    if k==(413,24):
        return [
            result("western","Western Reserve University","History instructor and professor","employment","high",B,
                "1910–1925, interrupted by World War I Army service",EARLY,
                "The Library of Congress records Schmitt's progression from instructor to professor at Western Reserve University.",
                "Chicago and the American Historical Association confirm the career and its military interruption. This was an earlier employer, not the final employer before OSS.",
                ("loc-schmitt","chicago","aha"),start="1910",end="1925",location=("Cleveland","Ohio","United States")),
            result("journal","Journal of Modern History","Founding editor","professional_affiliation","high",B,
                "1929–1946; overlaps university and OSS service",EARLY,
                "Schmitt edited the Journal of Modern History from its founding in 1929 through 1946.",
                "The sources document the editorial responsibility, not separate payroll, a publisher as employer, or an immediate predecessor.",
                ("chicago","loc-schmitt","aha"),start="1929",end="1946",location=("Chicago","Illinois","United States")),
            result("army","U.S. Army","Army service during World War I","military_assignment","high",B,
                "Service documented in 1918; duty and exact dates not specified",EARLY,
                "The Chicago and historical association accounts describe a World War I interruption of Schmitt's teaching for Army service.",
                "This was much earlier than the OSS appointment. Neither source gives a unit or connection between the two assignments.",
                ("chicago","aha"),start="1918"),
        ]
    if k not in ARMY_ROLES:
        return []
    _, code_date, _, layout=CARDS[k]
    date=historical_entry_date(code_date)
    basis=EARLY if k in {(413,11),(413,19),(413,25)} else OPEN
    reserve=layout==RES
    records=[result("army","U.S. Army Enlisted Reserve Corps" if reserve else "U.S. Army",
        "Enlisted Reserve Corps intake" if reserve else "Army intake; first posting not established",
        "military_assignment","high",A,"Intake date only; first duty and OSS transfer not dated",basis,
        f"The reviewed exact Army card dates {'Enlisted Reserve Corps' if reserve else 'Army'} intake to {date}.",
        "This does not give activation or the first posting." if reserve else "An Army intake date does not identify the first unit or an OSS transfer.",
        ("army","tech"),start=date)]
    if k in CODES:
        pg,label=CODES[k]
        records.append(result(None,None,label,"unknown","medium",A,"Civilian category recorded at Army intake",basis,
            f"The Army card records the civilian category: {label}.",
            "The code cannot establish the employer, narrower job title, or last civilian position.",
            ("army",f"code{pg}")))
    return records


def refine_existing(part,p,page,b845,b847):
    if page==412:
        role,=(a for a in b845["affiliations"] if a["key"]=="reeve-schley-army-cavalry-b845")
        timing=("A family death notice places the earlier Fort Riley service near the beginning of World War II without dating the year. "
                "An OSS report is documented by February 1944. Neither source identifies the immediate transfer or his rank at Fort Riley.")
        part["affiliations"].append(dict(role,role_title="Cavalry service at Fort Riley",start_date=None,
            date_precision="Early World War II; exact year not stated",pre_oss_temporal_basis=OPEN,research_notes=timing))
        claim,=(c for c in b845["claims"] if c["key"]=="other-preoss-reeve-schley-cavalry-b845")
        part["claims"].append(dict(claim,identity_match_assessment=SCHLEY,match_notes=SCHLEY,
            temporal_assessment=timing,sources=[dict(source_key=p+k) for k in ("family","usmc")]+
            [dict(source_key=p+k,support_type="context_only") for k in ("donovan","schley-sr")]))
    else:
        role,=(a for a in b847["affiliations"] if a["key"]=="bernadotte-schmitt-chicago-b847")
        timing=("Chicago records temporary teaching in 1924, with a regular professorship from 1925 to 1946 and the named chair from 1939. "
                "The appointment predates and overlaps OSS work. The chronology does not give a transfer, leave or final paid work date.")
        part["affiliations"].append(dict(role,immediate_pre_oss=False,last_civilian_pre_service=False,
            date_precision="Temporary teaching in 1924; regular professorship 1925–46; named chair from 1939",
            pre_oss_temporal_basis=EARLY,research_notes=timing))
        claim,=(c for c in b847["claims"] if c["key"]=="immediate-bernadotte-schmitt-chicago-b847")
        part["claims"].append(dict(claim,claim_type="other_pre_oss_affiliation",
            claim_text="Bernadotte E. Schmitt taught history at the University of Chicago before and across the years of his OSS service.",
            evidence_paraphrase="Chicago describes a 1924 temporary appointment; both collections establish the longer professorship and 1943–45 OSS service.",
            identity_match_assessment=BERN,match_notes=BERN,temporal_assessment=timing,
            sources=[dict(source_key=p+k) for k in ("chicago","loc-schmitt","aha")]))


def build(db,archive,started,completed):
    assert datetime.fromisoformat(started)<=datetime.fromisoformat(completed)
    verify(db,archive)
    files=("page412-schillace-schluter-review_batch-845","page413-schmagel-schmidt-review_batch-846",
           "page413-schmitt-schneider-review_batch-847")
    b845,b846,b847=[json.loads((ROOT/f"research/evidence-{i}_2026-10-16.json").read_text(encoding="utf-8")) for i in files]
    out=dict(bundle_version=P+"v1",reviewer=REVIEWER,sources=[],organizations=[],affiliations=[],claims=[],person_updates=[],research_attempts=[])
    for page in (412,413):
        p=P+f"p{page}-"
        cases={r:(n,BOX,prior,count,ident,status,variants,match,f"Box {BOX}: {step}",("army",*refs),roles(pg,r))
               for (pg,r),(n,_,prior,count,ident,status,refs,variants,match,step) in ROWS.items() if pg==page}
        docs=bibliography(p,page,b845,b846,b847)
        part=assemble(db,started,completed,docs,organizations(p,page,db),cases,
                      prefix=p,reviewer=REVIEWER,page=page,access_date=DATE)
        # The prior inspection date remains the citation date for a reused source
        # whose item is not observable in this pass.
        reused=("donovan","usmc","cia","schmagel-obit","mich")
        recorded={s["key"]:s["access_date"] for s in docs if s["key"] in {p+k for k in reused}}
        for src in part["sources"]:
            if src["key"] in recorded:
                src["access_date"]=recorded[src["key"]]
        refine_existing(part,p,page,b845,b847)
        for r,u,a in zip(cases,part["person_updates"],part["research_attempts"],strict=True):
            n,_,_,_,ident,_,_,_,match,_=ROWS[(page,r)]
            a.update(query_variant_type="box684_documentary_review",
                     query_text=f"{n}: printed index, eligible Army and literal name checks, dated employment and posting sources.",
                     rejection_reasons=match,candidate_sources_rejected=int(ident in {U,X} or (page,r) in {(412,43),(413,2),(413,15),(413,17)}))
            priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            if priority:
                u["archival_review_priority"]=priority
        for part_key in ("sources","organizations","affiliations","claims","person_updates","research_attempts"):
            out[part_key].extend(part[part_key])
    return out


def review_rows():
    return [("claim",_stable_id("claim",SUPERSEDED),"rejected",
             "The sources document overlapping appointments, not the final civilian job or transfer. The Chicago employer and earlier timeline remain published on the original affiliation.",
             REVIEWER,"batch-1420-v1")]


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for key,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str)):
        parser.add_argument(f"--{key}",type=kind,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as handle:
        writer=csv.writer(handle,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(review_rows())
