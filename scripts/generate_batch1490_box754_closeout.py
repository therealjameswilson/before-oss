"""Reconcile Box 754 careers and competing identities against pinned records."""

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
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 754, "2026-12-07", "b1490-box754-"
OUT = ROOT / f"research/evidence-box754-closeout_batch-1490_{DATE}.json"
OLD = (
    "evidence-page453-charlie-e-stringer-to-bernard-e-strozenski-review_batch-925_2026-10-26.json",
    "evidence-page453-harry-strozer-to-jack-r-stubbs-review_batch-926_2026-10-27.json",
    "evidence-page454-richard-w-stubbs-to-anton-m-sturrett-review_batch-927_2026-10-27.json",
)
CF, TEMP, VER, AMB = "conflicting_sources", "needs_temporal_review", "verified_employer_found", "ambiguous"
RESERVE = "enlisted_reserve_corps"
STRUB = ("The French officer index and the resistance discovery record agree on François Strub and his birth date. "
         "The Spanish archival inventory supplies a same-name pointer but gives no birth date. Neither French record supplies "
         "an OSS or Box 754 bridge; the rank in the officer inventory does not date a wartime posting.")
STUART = ("The obituary identifies Richard Kingsley Stuart, Washington and Lee study, early teaching and wartime OSS. "
          "The National Guard account identifies the corresponding principal; the CIA historical account corroborates later "
          "service. None distinguishes the two unranked Richard Stuart filings. Both return the same unlinked literal Army lead.")
STRUWE = ("Gould's CIA-published study identifies the Bielefeld native, building-trades apprenticeship in Germany, Manchester "
          "membership in the Free German League of Culture and OSS selection. The German foundation's biographical entry "
          "corroborates the trade and identifies bricklaying work in Britain. No source names a construction firm or establishes the last paid day.")
STUCKWISH = ("The protected Army card and contemporary trade press link the unusual name to the WSOY engineer. In 1939 the "
             "trade press called the station formerly WJBL and reported his advancement to technical supervisor after roughly "
             "a year as chief engineer. The June 1942 item again calls him chief engineer and reports Signal Corps service. "
             "The 1944 industry roster independently lists him in the Army. The exact Army card records March 8, 1943. "
             "These sources do not resolve the first active-duty day, OSS transfer, or precise departure from WSOY.")
ZBIG = ("The Polish article and reproduced personnel card identify Strzeliński as Paprzycki. They support the broad Polish "
        "military pathway and earlier conscripted service; surrender is dated in November 1943, not an exact Polish enlistment. "
        "Later recruitment or training is not proof of a formal separation from the Polish force.")

# Printed name, previous identity and status, new status, new evidence judgment, next action.
ROWS = {
 453: {
 12:("Joan M Strong",U,ARCHIVE,ARCHIVE,"The unnumbered name has no independent institutional or protected identifier. Other Joan Strong results do not establish her wartime context.","Use the signed full name and dated appointment to isolate period employment."),
 13:("Philip D Strong",H,OCC,OCC,"The exact November 1942 Enlisted Reserve Corps card lists a student category without a school. Philip G Strong, the Marine in the published service history, is a separate candidate.","Seek original reporting orders and the school; do not transfer the Marine officer's earlier banking."),
 14:("Sherman I Strong",AMB,ARCHIVE,ID,"The same initialized name in the Army register is a plausible candidate, but the unnumbered OSS row does not establish rank, protected identity or an earlier appointment.","Compare the register entry with a signed full name and original personnel orders."),
 15:("Philip Strongin",H,OCC,OCC,"The exact April 1942 Army card lists commercial artists. A second literal card does not establish a second posting or a named workplace.","Compare period studio or agency records with the signed work statement, not a namesake's later address."),
 16:("Edward K Stropp",U,ARCHIVE,ARCHIVE,"The distinctive initialized name has no confirming Army literal result or institution linked to the unnumbered filing.","Find a signed expanded name and dated duties or employer in the file."),
 17:("Jaunita H Strosnider",U,ARCHIVE,ARCHIVE,"The page image spells Jaunita, not Juanita. Transposed-vowel spelling is a search variant, not an independent identity clue.","Verify the spelling against the signature before reviewing period directories or appointment records."),
 18:("Jeanne H Stroud",U,ARCHIVE,ARCHIVE,"No dated employer or identifiable agency is tied to the full initialized index name. Jean Stroud and similarly named records are not corrections.","Find full signature, entry date, and the appointing office."),
 19:("Robert L Stroud",U,ARCHIVE,ID,"Six literal Army candidates give competing chronology, without a protected field on this row to select among them.","Require two independent identifiers in addition to the name."),
 20:("Ray M Stroupe",AMB,ARCHIVE,ID,"Declassified archival endorsements corroborate Army infantry rank for the candidate, but their dates are not the publication dates of the stamped records. No original OSS identity bridge has been located.","Compare signature, rank and the date on the endorsement with the actual OSS appointment; do not backdate a postwar directory."),
 21:("Harry D Strouse","conflicting",CF,CF,"The existing older/younger identity conflict remains. Family relation and initials do not select the signed OSS file.","Seek the actual signature and original dated military or civilian description for both candidates."),
 22:("Bernard B Strozenski",H,OCC,OCC,"The nonshared protected match has a name disagreement. Earlier review accepted the protected bridge only for this row. The Army category is student; no school is named.","Check the signed initial and occupation field on the original; do not share this result with Bernard E."),
 23:("Bernard E Strozenski",AMB,ARCHIVE,ID,"The neighboring B row's protected card cannot be assigned to the E row. No independent Army literal hit.","Compare both original folders before linking either school, alias or employer."),
 24:("Harry Strozer",AMB,ARCHIVE,ID,"The period San Francisco directory names a telegraph operator at Dutro & Co., but the unranked OSS row lacks a location, middle name or other independent bridge.","Find a dated OSS link to the California directory entry before accepting a company."),
 25:("Francois Strub",AMB,ARCHIVE,ID,STRUB,"Compare the OSS file against French GR 8 YE 117632 and Spanish AGMG DCME box 305370, expediente 13523; request the original dated postings."),
 26:("Byron T Strubbs",H,OCC,OCC,"The protected March 1943 card uses Stubbs. The earlier documentary bridge supports the variant but not an employer for the photographers category.","Inspect the signed surname and dated photographer employment or assignment."),
 28:("Benjamin Strunk",AMB,ARCHIVE,ID,"No independent literal card bridges this unnumbered entry. The following Benjamin F card cannot supply this row's chronology.","Compare both source folders with signatures and protected identifiers."),
 29:("Benjamin F Strunk",H,OCC,OCC,"The accepted October 1942 Army card records a metal-stamping category and does not identify a plant or duties at enlistment.","Find the employer in signed work history; keep Benjamin without F separate."),
 30:("Norman W Strunk",U,ARCHIVE,ID,"The single name lead has no independent personnel identifier and may not represent the indexed man.","Compare the full signed name and prewar location against the literal card."),
 31:("Joseph L Strup",H,OCC,OCC,"The exact October 1942 record yields a mechanics category without a named employer.","Seek the dated work statement and first original branch orders."),
 32:("Walter Struwe",H,OCC,OCC,STRUWE,"Inspect Box 754 and the Manchester work and membership registers for an employer, exact dates, and any intervening appointment."),
 34:("Zbigniew Strzelinski",H,ARCHIVE,TEMP,ZBIG,"Seek his Polish enlistment and delegation orders and the original OSS chronology. Do not infer civilian employment."),
 35:("Arthur W Stuart",H,OCC,OCC,"The August 1943 protected match supports a management category for this first Arthur W, without naming an employing organization.","Seek signatures and signed work history; do not assign this card to row 36."),
 36:("Arthur W Stuart",AMB,ARCHIVE,ID,"The comparison-only zero-padded field misses. The only literal card does not independently connect to this second Arthur W.","Retain both rows and compare original protected fields and postings."),
 37:("Charles E Stuart",U,ARCHIVE,ID,"Seven literal cards do not supply two corroborating identifiers beyond the name.","Get the wartime posting and signature from Box 754 before choosing among the candidates."),
 38:("Chester J Stuart",U,ARCHIVE,ARCHIVE,"The initialized name produces no Army literal bridge. No named employment can be distinguished from similar Stuart entries.","Locate the earliest dated personnel action and signed full name."),
 39:("Ernest A Stuart",U,ARCHIVE,ID,"The one literal Army result remains a common-name candidate without two identifiers.","Compare unit and signed full name before using the card's civilian category."),
 40:("James Stuart",U,ARCHIVE,ID,"Four literal cards and an unrelated-to-the-row missionary-priest lead cannot resolve this common uninitialized name.","Use full signature, wartime geography and another independent identifier before adopting a biography."),
 41:("Jean F Stuart",U,ARCHIVE,ARCHIVE,"No literal Army lead resolves the middle initial. Gender or duties cannot be inferred from the given name.","Check a dated official appointment and employer or institution."),
 42:("Kimberly Stuart",U,ARCHIVE,ARCHIVE,"The printed name was checked; no supporting Army card or dated institutional record is linked. A different modern spelling or person is not adopted.","Verify a signature and whether the filing uses an alias rather than guessing from the given name."),
 43:("Richard Stuart",AMB,ARCHIVE,ID,STUART,"This row's comparison-only padded field misses. Compare both original folders and Washington and Lee registration before attaching the principal's career."),
 44:("Richard Stuart",AMB,ARCHIVE,ID,STUART,"This row has no comparison-eligible protected field. Identify the signed person independently; the preceding row's padded miss does not resolve this row."),
 45:("Roger M Stuart",U,ARCHIVE,ID,"The zero-padded comparison misses, and no literal candidate resolves the protected field.","Check unaltered protected field and signed full middle name in the original jacket."),
 46:("Jack R Stubbs",H,OCC,OCC,"The exact November 1944 Army intake identifies a student category, but neither the alternative literal hit nor the accepted card names the school.","Verify the school and the distinct date military or OSS duty began."),
 },
 454: {
 1:("Richard W Stubbs",U,ARCHIVE,ID,"One literal card lacks an independent bridge to this unnumbered filing. Richard Stuart and Byron Stubbs are not identity evidence.","Verify the original middle name and a second independent identifier."),
 2:("Henri Stuber",U,ARCHIVE,ARCHIVE,"No literal Army bridge supports Henri, Henry, or a different Stuber spelling. The surname cannot establish nationality or a rank.","Check signed name and dated foreign or U.S. personnel papers."),
 3:("Charles H Stubing",U,ARCHIVE,ARCHIVE,"The bounded literal comparison found no supporting intake card. Later same-name records do not identify pre-OSS work.","Ask for the signed full name and documented pre-OSS institution."),
 4:("Albert E Stucchio",H,ARCHIVE,TEMP,"The exact December 1942 Army card verifies an accession, but code 093 is undefined in the reviewed technical list and the first posting is not established.","Find original first orders and signed civilian employment; do not infer occupation from the undefined code."),
 5:("Frances J Stuckart",H,OCC,OCC,"The prior reviewed protected bridge uses Francis on the Army card, where the occupation is a motor-vehicle mechanic grouping. The printed Frances is retained.","Verify signed spelling and a named workplace before assigning the occupation to an employer."),
 6:("Milburn Stuckwish",H,VER,VER,STUCKWISH,"Compare the original Signal Corps paperwork and the signed history of WSOY/WJBL work; determine when he actually entered active duty and OSS."),
 },
}

PINS = {
 (453,13):("1942-11-11","992","name_agrees",RESERVE),
 (453,15):("1942-04-27","044","name_agrees",ENTRY),
 (453,22):("1944-07-03","992","name_conflict",ENTRY),
 (453,26):("1943-03-12","983","name_conflict",ENTRY),
 (453,29):("1942-10-30","688","name_agrees",ENTRY),
 (453,31):("1942-10-17","056","name_agrees",ENTRY),
 (453,35):("1943-08-16","097","name_agrees",ENTRY),
 (453,46):("1944-11-03","992","name_agrees",ENTRY),
 (454,4):("1942-12-14","093","name_agrees",ENTRY),
 (454,5):("1942-11-28","781","name_conflict",ENTRY),
 (454,6):("1943-03-08","983","name_agrees",ENTRY),
}
PAD = {(453,36),(453,43),(453,45)}
LITERAL = {(453,13):1,(453,15):2,(453,19):6,(453,29):1,(453,30):1,(453,31):1,(453,35):1,(453,36):1,
           (453,37):7,(453,39):1,(453,40):4,(453,43):1,(453,44):1,(453,46):2,(454,1):1,(454,4):1}
OCCS = {
 (453,13):("philip-d-strong","b925"), (453,15):("philip-strongin","b925"), (453,22):("bernard-b-strozenski","b925"),
 (453,26):("byron-t-strubbs","b926"),(453,29):("benjamin-f-strunk","b926"),(453,31):("joseph-l-strup","b926"),
 (453,35):("arthur-w-stuart","b926"),(453,46):("jack-r-stubbs","b926"),
 (454,5):("frances-j-stuckart","b927"),(454,6):("milburn-stuckwish","b927"),
}


def verify(db,archive):
    rows=db.execute("""
      SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),
             s.archive_location,s.source_record_id,p.person_id,p.identity_status,
             s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
      FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
      WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    expected=[(pg,r,v[0],"","","230/86/41/05") for pg,band in ROWS.items() for r,v in band.items()]
    if len(rows)!=39 or len({r[7] for r in rows})!=39 or [r[:6] for r in rows]!=expected:
        raise ValueError("Box 754 no longer matches the visually checked index map.")
    if any(r[8]!=ROWS[r[0]][r[1]][1] for r in rows):
        raise ValueError("Box 754 baseline identity changed.")
    positions={r[6:8]:r[:2] for r in rows}
    plans,diag=plan(db,453,454,True)
    scoped={positions[k]:v for k,v in diag.items() if k in positions}
    if set(scoped)!=set(PINS)|PAD or any(v["shared_identifier"] or
        (v["comparison_basis"]=="seven_digit_zero_padded_lead")!=(k in PAD) for k,v in scoped.items()):
        raise ValueError("Box 754 protected comparison plan changed.")
    selected={k:[v for v in hits if (v.source_record_id,v.person_id) in positions] for k,hits in plans.items()}
    exact={}
    for card in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        pos=positions[card.source_record_id,card.person_id]
        if pos in exact:
            raise ValueError("Multiple exact Box 754 Army cards.")
        exact[pos]=(historical_entry_date(card.entry_date_code),card.occupation_code,card.alignment,card.card_layout)
    if exact!=PINS:
        raise ValueError("Box 754 pinned Army card comparison changed.")
    literal={}
    for offset in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            r[:2]: NameProbe(tuple(_tokens(" ".join(filter(None,r[9:13])))),r[13],True) for r in rows[offset:offset+24]}))
    if any(r.saturated for r in literal.values()) or {k:len(v.leads) for k,v in literal.items() if v.leads}!=LITERAL:
        raise ValueError("Box 754 bounded literal comparison changed.")


def documents(old,pg,p):
    index,army,tech,_=official()
    span="453 rows 12–26, 28–32, 34–46" if pg==453 else "454 rows 1–6"
    docs=[dict(index,key=p+"index",stable_url=index["stable_url"]+f"#page={pg}",archival_identifier="RG 226, Entry A1-224, Box 754",
               locator=f"Printed p. {span}; visually checked names, boxes and location."),
          dict(army,key=p+"army",locator="Box 754 protected exact and bounded literal comparisons; no protected fields retained here."),
          dict(tech,key=p+"tech",locator="PDF images 44–46; card layout and Army date-field semantics.")]
    inherited={
      453:{"codes":"army-codes-b926","strong":"army-register-sherman-strong-b925","stroupe":"army-review-ray-stroupe-b925",
           "strouse1":"prairie-flier-harry-strouse-b925","strouse2":"scottish-rite-harry-strouse-jr-b925","strub":"geneafrance-francois-strub-b926",
           "strozer":"sf-directory-harry-strozer-b926","gould":"gould-walter-struewe-b926","polish":"chojniczanin-zbigniew-strzelinski-b926",
           "guard-story":"dvids-richard-stuart-b926"},
      454:{"codes":"army-codes-b927","radio42":"broadcasting-milburn-stuckwish-b927"},
    }[pg]
    docs.extend(dict(prior_item(old,"sources",oldkey),key=p+key) for key,oldkey in inherited.items())
    if pg==453:
        docs.extend([
          source(p+"marines","https://www.usmcu.edu/Portals/218/Herringbone%20Cloak%20-%20GI%20Dagger%20Marines%20Of%20The%20OSS.pdf#page=131",
                 "Herringbone Cloak—GI Dagger: Marines of the OSS","Major Robert E. Mattingly","Marine Corps University",None,
                 "Chapter VIII; biographical distinction between Philip G Strong and Philip D Strong.",B),
          dict(source(p+"shd","https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2020-01/SHDGR_REP_8YE_O-Z.pdf#page=320",
                      "Sous-série GR 8 YE: Dossiers individuels des officiers de l'armée de Terre, O–Z",None,"Service historique de la Défense",None,
                      "PDF image 320; infantry lieutenant François Strub; identifying date, not a wartime service period.",A),
               archival_identifier="GR 8 YE 117632"),
          dict(source(p+"agmg","https://www.mpr.gob.es/memoriademocratica/archivos-estatales/Documents/AGM%20Guadalajara/DCME.%20Web.pdf#page=290",
                      "Archivo General Militar de Guadalajara: DCME inventory",None,"Archivo General Militar de Guadalajara",None,
                      "Printed p. 284, PDF image 290; François Strub, France; no date or OSS link.",A),
               archival_identifier="AGMG DCME caja 305370, expediente 13523"),
          source(p+"gould-cia","https://www.cia.gov/resources/csi/static/OSS-and-London-Germans.pdf#page=23",
                 "The OSS and the London Free Germans","Jonathan S. Gould","Studies in Intelligence, CIA Center for the Study of Intelligence",
                 "2002","PDF image 23, printed p. 39; Bielefeld, apprenticeship and Manchester association. Note 39 points to RG 226 Entry 210, Boxes 295/298.",C),
          source(p+"handbook","https://www.bundesstiftung-aufarbeitung.de/de/recherche/kataloge-datenbanken/biographische-datenbanken/walter-struewe",
                 "Strüwe, Walter — Handbuch der Deutschen Kommunisten","Hermann Weber; Andreas Herbst","Bundesstiftung zur Aufarbeitung der SED-Diktatur",
                 None,"Biographical entry: bricklaying trade and Manchester work; full indexed item text inspected, direct host returned 403.",B),
          source(p+"stuart-obit","https://www.dignitymemorial.com/obituaries/east-lansing-mi/richard-stuart-10172693",
                 "Richard Kingsley Stuart obituary",None,"Gorsline Runciman Funeral Homes / Dignity Memorial","2021",
                 "Opening career paragraph; full name, education, teaching and wartime OSS. Neither indexed row identified.",C),
          source(p+"stuart-cia","https://www.cia.gov/resources/csi/static/Transitioning-into-CIA.pdf#page=19",
                 "Transitioning into CIA: The Strategic Services Unit in Indonesia","William J. Rust","Studies in Intelligence, CIA Center for the Study of Intelligence",
                 "2016-03","Printed p. 19; wartime–postwar continuity and later State Department career, context only.",C),
        ])
    else:
        docs.extend([
          source(p+"radio39","https://www.worldradiohistory.com/Archive-BC/BC-1939/1939-12-01-BC.pdf#page=48",
                 "Broadcasting, December 1, 1939",None,"Broadcasting Publications, Inc.; World Radio History scan","1939-12-01",
                 "Printed p. 48, In the Control Room; prior chief engineer and newly named technical supervisor.",C),
          source(p+"rename","https://www.worldradiohistory.com/Archive-All-BC/Broadcasting-Magazine/BC-1939/1939-11-15-BC.pdf#page=26",
                 "Broadcasting, November 15, 1939",None,"Broadcasting Publications, Inc.; World Radio History scan","1939-11-15",
                 "PDF image 26; WJBL radio callsign changed to WSOY in Decatur.",C),
          source(p+"radio44","https://www.worldradiohistory.com/Archive-BC-YB/1944/1944-BC-YB.pdf#page=52",
                 "1944 Broadcasting Yearbook",None,"Broadcasting Publications, Inc.; World Radio History scan","1944",
                 "Printed p. 50, PDF image 52; WSOY staff member listed as an Army private.",C),
        ])
    return docs


def roles(pg,r):
    pin=PINS.get((pg,r))
    if pin and pin[2]=="name_agrees" and (pg,r)!=(454,6):
        day,_,_,layout=pin
        reserve=layout==RESERVE
        early=day<"1942-06-13"
        role="Enlisted Reserve Corps record; activation unknown" if reserve else "Army intake; first posting not established"
        return [result("army-org","U.S. Army",role,"military_assignment","high" if early else "medium",A,
                       "Recorded Army date only; no release or posting established",EARLY if early else OPEN,
                       f"The matching Army {'reserve record' if reserve else 'intake record'} is dated {day}.",
                       "A reserve or Army entry date does not name an employer or establish active-duty or OSS transfer dates.",
                       ("army","tech"),start=day)]
    if (pg,r)==(453,32):
        return [
          result(None,None,"Bricklayer; earlier building-trades apprentice","unknown","high",B,
                 "Construction apprenticeship reported 1921–1933; bricklaying in Manchester before OSS; individual work dates unstated",EARLY,
                 "Gould reports building-trades apprenticeship and the German biographical handbook identifies pre-OSS bricklaying in Britain.",
                 "The evidence documents the trade, not a named employer, contract or date on the last job.",
                 ("handbook","gould-cia"),location=("Manchester",None,"United Kingdom")),
          result("league","Free German League of Culture","Member","professional_affiliation","high",C,
                 "In Manchester before 1944 OSS selection; joining and departure dates unstated",EARLY,
                 "Gould's CIA-published history says Strüwe joined the Free German League of Culture after settling in Manchester.",
                 "Membership does not establish salaried employment or a handover from the league to OSS.",
                 ("gould-cia",),("handbook",),location=("Manchester",None,"United Kingdom")),
        ]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    combined={}
    variants={(453,17):["Juanita H Strosnider"],(453,26):["Byron T Stubbs"],(453,32):["Walter Strüwe","Walter Struewe"],
              (453,34):["Zbigniew Strzeliński","Zbigniew Paprzycki"],(454,5):["Francis J Stuckart"],(454,6):["Milburn H Stuckwish"]}
    for pg,rows in ROWS.items():
        p=f"{P}p{pg}-"
        extras={453:{13:("marines",),14:("strong",),20:("stroupe",),21:("strouse1","strouse2"),
                     24:("strozer",),25:("shd","agmg","strub"),32:("gould","gould-cia","handbook"),34:("polish",),
                     43:("guard-story","stuart-obit","stuart-cia"),44:("guard-story","stuart-obit","stuart-cia")},
                454:{6:("radio39","rename","radio42","radio44")}}[pg]
        orgs=[existing_org(db,p+"army-org",ARMY_ID)]
        if pg==453:
            orgs.append(existing_org(db,p+"league","0d2368a8-6491-50fb-9895-76df57d2a3cb"))
            orgs.append(existing_org(db,"polish-armed-forces-west-b926","8043a812-1527-5eab-af0c-08670108993d"))
        else:
            wsoy=existing_org(db,"wsoy-b927","97b512d4-c827-5662-80b6-81c6f7c6f491")
            orgs.append(dict(wsoy,aliases=sorted(set(wsoy["aliases"])|{"WJBL"}),
                             normalization_notes="The station in Decatur used WJBL before the 1939 WSOY callsign change, as documented in Broadcasting, November 15 and December 1, 1939. No modern ownership is inferred."))
            orgs.append(existing_org(db,"us-army-signal-corps-b927","37fe0e48-9745-5a0a-8e04-6be9bc7c5c91"))
        cases={r:(name,BOX,previous,1,identity,new,variants.get((pg,r)),note,f"Box 754: {next_action}",
                  ("army",*extras.get(r,()),*(("tech","codes") if (pg,r) in OCCS else ())),roles(pg,r))
               for r,(name,identity,previous,new,note,next_action) in rows.items()}
        bundle=assemble(db,started,completed,documents(old,pg,p),orgs,cases,prefix=p,page=pg,access_date=DATE,
                        reviewer="Before OSS: Box 754 documentary closeout")

        def amend(table,key,**changes):
            bundle[table].append(dict(prior_item(old,table,key),**changes))

        def cite(*support,context=()):
            return [dict(source_key=p+k) for k in support]+[dict(source_key=p+k,support_type="context_only") for k in context]

        for (page,r),(stem,batch) in OCCS.items():
            if page!=pg:
                continue
            day,code,_,layout=PINS[pg,r]
            timing=f"{day} dates the {'reserve record' if layout==RESERVE else 'Army record'}, not the last civilian work or study date."
            amend("affiliations",f"{stem}-occupation-{batch}",relationship_type="student" if code=="992" else "unknown",
                  end_date=None,employer_name_status=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=timing)
            amend("claims",f"occupation-{stem}-{batch}",evidence_excerpt=None,temporal_assessment=timing,
                  sources=cite("army","codes",context=("tech",)))
        if pg==453:
            for r in (43,44):
                amend("claims",f"identity-richard-k-stuart-candidate-row{r}-b926",evidence_excerpt=None,
                      evidence_paraphrase=STUART,identity_match_assessment=STUART,match_notes=STUART,
                      temporal_assessment="Education and prewar school work concern the candidate only, not either index row.",
                      sources=cite("guard-story","stuart-obit",context=("index","army","stuart-cia")))
            amend("claims","identity-francois-strub-candidate-b926",evidence_excerpt=None,
                  evidence_paraphrase=STRUB,identity_match_assessment=STRUB,match_notes=STRUB,
                  temporal_assessment="Officer inventory and resistance pointer give identity clues but no date of pre-OSS Army assignment.",
                  sources=cite("shd",context=("agmg","strub","index")))
            amend("claims","identity-walter-struewe-b926",evidence_excerpt=None,evidence_paraphrase=STRUWE,
                  identity_match_assessment=STRUWE,match_notes=STRUWE,
                  sources=cite("gould-cia","gould",context=("index","handbook")))
            amend("affiliations","walter-struewe-exiled-trade-unionist-b926",start_date=None,end_date=None,
                  date_precision="Presented to OSS recruiter in late August 1944; dates of trade-union affiliation unstated",
                  research_notes=STRUWE)
            amend("claims","immediate-walter-struewe-b926",evidence_excerpt=None,sources=cite("gould",context=("gould-cia","handbook")))
            amend("affiliations","zbigniew-strzelinski-polish-armed-forces-b926",start_date=None,end_date=None,
                  date_precision="After November 1943 surrender and prior to OSS training; original Polish assignment and release dates unverified",
                  research_notes=ZBIG)
            amend("claims","immediate-zbigniew-strzelinski-polish-forces-b926",evidence_excerpt=None,
                  temporal_assessment=ZBIG,sources=cite("polish"))
        else:
            amend("affiliations","milburn-stuckwish-wsoy-b927",start_date=None,end_date=None,
                  role_title="Chief engineer; reported technical supervisor",employer_name_status="named",
                  date_precision="Chief engineer for about a year by December 1939; reported Signal Corps transition in June 1942; exact work dates unknown",
                  research_notes=STUCKWISH)
            amend("claims","last-civilian-milburn-stuckwish-wsoy-b927",evidence_excerpt=None,
                  claim_text="Milburn H Stuckwish worked as chief engineer at Decatur's WSOY, formerly WJBL. A 1939 report notes an appointment as technical supervisor; the station was his last documented civilian employer before military service.",
                  evidence_paraphrase=STUCKWISH,identity_match_assessment=STUCKWISH,match_notes=STUCKWISH,
                  temporal_assessment=STUCKWISH,sources=cite("radio39","radio42",context=("rename","radio44","army")))
            amend("affiliations","milburn-stuckwish-signal-corps-b927",start_date=None,end_date=None,
                  role_title="Signal Corps member; engineering instruction was reported as planned",research_notes=STUCKWISH,
                  date_precision="Signal Corps reported in June 1942; Army intake record dated March 1943; activation, instruction dates and OSS transfer not established")
            amend("claims","immediate-milburn-stuckwish-signal-corps-b927",evidence_excerpt=None,
                  evidence_paraphrase=STUCKWISH,temporal_assessment=STUCKWISH,sources=cite("radio42",context=("army","radio44","tech")))
        for r,u,a in zip(rows,bundle["person_updates"],bundle["research_attempts"],strict=True):
            name,_,_,_,note,_=rows[r]
            u["archival_review_priority"],=db.execute(
                "SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            a.update(query_text=f'"{name}": visible index row {pg}/{r}; check existing evidence, bounded Army fields and cited archival materials.',
                     query_variant_type="box754_documentary_review",rejection_reasons=note,
                     candidate_sources_rejected=int((pg==453 and r in {13,14,19,20,21,23,24,25,28,30,36,37,39,40,43,44,45}) or
                                                    (pg==454 and r in {1,4,5,6})))
        for k,v in bundle.items():
            if isinstance(v,list):
                combined.setdefault(k,[]).extend(v)
            else:
                combined[k]=v
    combined["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(combined)
    return combined


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("database","army-archive"):
        parser.add_argument("--"+field,required=True,type=Path)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
