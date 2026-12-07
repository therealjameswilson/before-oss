"""Review Box 753 against pinned military data and newly inspected primary sources."""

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
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, POSS, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, DATE, P = 753, "2026-12-07", "b1489-box753-"
OUT = ROOT / f"research/evidence-box753-closeout_batch-1489_{DATE}.json"
OLD = ("evidence-page452-william-s-strauss-to-theophanes-g-strimenos-review_batch-924_2026-10-26.json",
       "evidence-page453-charlie-e-stringer-to-bernard-e-strozenski-review_batch-925_2026-10-26.json",
       "evidence-area-b-staff-and-herbert-review_batch-037_2026-07-29.json")
PRE, VER, CF, TEMP = "documented_prewar_employer_found","verified_employer_found","conflicting_sources","needs_temporal_review"
STRITMAN = ("The uncommon exact initialized name, Minnesota professional and education records, and independent commissioned Army "
            "service distinguish the indexed captain from unlinked names. The September 1941 trade bulletin names Minneapolis Public "
            "Library; its chairman title belongs to a professional association. The library's October staff bulletin schedules him "
            "for the November exhibit. Neither source specifies his library position, uninterrupted tenure, or the date he left.")
STREETER = ("The wartime OSS connection is corroborated by the declassified postwar memorandum. Éva Petrás's archival account "
            "identifies Elemér Strasser, earlier study and Czechoslovak Army service, but cites Box 752 rather than the index's Box 753. "
            "The name and sequence remain qualified pending a direct folder comparison; no years of schooling or paid civilian work are inferred.")
STRIMENOS = ("An original OSS interview identifies the exact person with a matching protected field. The Army intake card dates "
             "entry to November 25, 1940, compatible with his reported Alabama National Guard entry, and supports a waiter category. "
             "The interview separately dates OSS assignment to September 1943 and describes earlier work at an unnamed Mobile café.")
STROBL = ("The exact Army intake card identifies Anthony J Strobl. The interview-based history gives the December 1938 first assignment "
          "at Disney and connects departure to Army service. A 1942 newspaper names Tony Strobl among the former Disney artists at Morris "
          "Field. Army intake is dated December 5, 1941, not the exact last day at the studio or the date of transfer to OSS.")
STROMSHEIM = ("The Norwegian museum and Independent obituary describe prior construction work and wartime Norwegian service. "
              "The unusual name is compatible with the index, but original U.S. linkage is not yet established. The reports do not "
              "identify a prewar firm, employment dates, self-employment, or an OSS transfer. The later Fjeldhammer Brug lead is not backdated.")
STRIKE = ("The Sons of Pericles history puts Army service before Navy service; the obituary describes a Navy role predating Army "
          "reporting. The potentially related January 1941 Army card has no protected bridge to the index. Preserve the disagreement "
          "without assigning a pre-OSS unit or an employer. The 1939–1940 Sons presidency remains a volunteer office, not a job.")

# Printed name, prior identity and state, attempts, new identity and state, review note, next action.
ROWS = {
 452: {
 30:("Stephen Streeter",POSS,ARCHIVE,3,POSS,TEMP,STREETER,"Compare RG 226 Entry 224 Boxes 752 and 753 and Czechoslovak military records for dates and employment before 1943."),
 31:("Thomas W Streeter","conflicting",CF,3,"conflicting",CF,"The protected field selects another full name, and the exact literal scan provides no Thomas W card. No coded occupation is assigned.","Compare the signed identifier and full name in the jacket before matching any civilian occupation."),
 32:("Robert E Streif","ambiguous",ARCHIVE,3,"ambiguous",ID,"No literal card verifies this spelling or authorizes combining it with Robert E Strief. A transposition is a search alias only.","Compare both physical folders, signatures, assignments and any protected identifiers side by side."),
 33:("Walter H Streilein","ambiguous",ARCHIVE,3,"ambiguous",ID,"The November 1945 literal lead is later than OSS and has no protected match. It does not establish the identity of the wartime filing.","Use signed full name and independent pre-October-1945 service context to distinguish competing candidates."),
 34:("Kathleen Streissguth",U,ARCHIVE,3,U,ARCHIVE,"Neither the rare exact name nor variant spelling resolves the original hiring context. The name does not establish nationality or an employer.","Find the signed hiring record and any dated institutional affiliation in the Box 753 file."),
 35:("Pierre D Streit",H,OCC,3,H,OCC,"The nonshared June 1943 Army record reports a student category without identifying a school. The Federal Union Europe role is documented in the postwar literature only.","Find a dated school register connected to the signed name. Do not inherit a relative's employer or backdate the 1950s role."),
 36:("J E Strick",U,ARCHIVE,3,U,ARCHIVE,"Search variants and the Army pass do not expand either initial. Nicholas L Strike is a separate printed person, not a spelling correction.","Seek full signature and work or military statement without choosing an expanded name from snippets."),
 37:("Bessie Strickland",U,ARCHIVE,3,U,ARCHIVE,"The unnumbered row lacks a distinctive middle name or service clue; no same-name period record has an independent wartime bridge.","Find the dated appointment or full name and workplace before checking likely directories."),
 38:("Irene Strickland",U,ARCHIVE,3,U,ARCHIVE,"The exact-name and literal checks do not tie a period workplace to this unnumbered filing. Other Strickland records do not establish her identity.","Check the signed personnel record for name variants, service or civil status and dated work."),
 39:("Mary W Strickland",U,ARCHIVE,3,U,ARCHIVE,"The middle initial does not distinguish an Army or civilian record in the accessible sources. No later same-name role is adopted.","Use a signed expanded middle name, wartime location and one independent corroborator before merging leads."),
 40:("Robert E Strickland",U,ARCHIVE,3,U,ID,"Ten literal cards include conflicting dates and occupations; the index gives no protected field to distinguish them. The similarly named Robert A Stricklin is separate.","Require a signed name and at least two independent identifiers before accepting the common-name candidate."),
 41:("William C Strickland",H,OCC,3,H,OCC,"The exact nonshared field gives April 1941 Army intake. Its occupational category names no employing organization. Nine literal hits are different from the exact card's expanded name.","Verify the full signature and named employment; do not share this evidence with row 42."),
 42:("William C Strickland",U,ARCHIVE,3,U,ID,"The comparison-only seven-digit padded field misses. The preceding line's exact card and the literal common-name results cannot be attached to this filing.","Inspect this folder's unaltered protected field and unit dates; retain both index rows."),
 43:("Robert A Stricklin",H,OCC,3,H,OCC,"The exact August 1943 intake is specific to this spelling and middle initial. Its coded occupation has no employer or civilian work date.","Check the signed work history and first unit orders; do not combine with Robert E Strickland."),
 44:("Robert E Strief","ambiguous",ARCHIVE,3,"ambiguous",ID,"The alternate Strief spelling is printed in a distinct row and does not resolve the Streif candidate. The Army probe returned no confirming literal card.","Compare signatures and source documents before any entity decision."),
 45:("Nicholas L Strike",POSS,ARCHIVE,3,POSS,TEMP,STRIKE,"Compare original Navy and Army reporting and release papers, then determine whether they belong to the OSS file."),
 46:("Theophanes G Strimenos","confirmed",OCC,3,"confirmed",OCC,STRIMENOS,"Locate a dated Mobile café employer record and original orders for the last assignment before OSS. Do not use a family firm without documentary evidence."),
 },
 453: {
  1:("Charlie E Stringer",H,OCC,1,H,OCC,"The exact January 1943 card carries the apprentice category without identifying a trade employer or giving dates of work. The exact name differs from the strict literal probe.","Locate the named apprenticeship agreement and first personnel orders."),
  2:("James A Stringer",H,ARCHIVE,1,H,ARCHIVE,"The exact March 1946 card is after OSS and its work code is not interpreted. Two earlier literal cards are not protected matches.","Find an earlier dated personnel action and signature before attributing any service or work."),
  3:("Elden R Stringfellow",U,ARCHIVE,1,POSS,ID,"A BYU finding aid supplies an Elden Stringfellow Navy candidate and wartime papers. It does not print the middle initial or establish the OSS posting. The Douglas Stringfellow biography is not this person.","Compare BYU MSS 2350 Series 8 File 1413 and Navy orders against the signature and wartime identity in Box 753."),
  4:("Horace Stringfellow",H,OCC,1,H,OCC,"The nonshared card dates Army intake to July 1941 and gives the historical line-work grouping. No utility or telephone company is named.","Verify named work and original orders; the card is not evidence of a later transfer date."),
  5:("Harry R Stritman",POSS,ARCHIVE,1,H,PRE,STRITMAN,"Locate the library personnel appointment, pay-grade record and separation; compare the Army commission and OSS assignment dates."),
  6:("Anthony J Strobl",H,VER,1,H,VER,STROBL,"Verify Disney's appointment and departure records, and use the dated wartime correspondence to check the Army sequence before any OSS posting."),
  7:("Sylvia S Strohman",U,ARCHIVE,1,U,ARCHIVE,"The Army literal comparison misses. Other Strohman names and the postwar shop listing do not identify this person or an employer.","Seek signed variant and wartime appointment to target period directories without transferring a namesake business."),
  8:("Lester A Stromberg",U,ARCHIVE,1,U,ARCHIVE,"No exact literal Army card or corroborated early career was tied to the unnumbered index row.","Find signed name, branch or administrative unit, and dated workplace from the file."),
  9:("Edmund I Stromholt",H,"completed",1,H,"completed","The earlier original newspaper says Edmund; the NPS rendering says Edward and provides a compatible Norwegian Army to OSS sequence. Nothing in this comparison validates a civilian employer or a precise release from his prior unit.","Retain the name discrepancy; seek his signed Allied service order and earliest dated OSS appointment."),
 10:("Birger Stromsheim",POSS,PRE,1,POSS,TEMP,STROMSHEIM,"Compare the indexed jacket with the reported British archival reference HS 9/1424/2, and locate a prewar contractor register and original enrollment orders."),
 11:("David F Strong",U,ARCHIVE,1,U,ARCHIVE,"The Army literal comparison and initialized search did not identify a linked date, unit or career. Other David Strong filings are not evidence for this row.","Check a full signed name and two corroborating clues in the indexed personnel file."),
 },
}

PINS = {
 (452,31):("1942-07-16","776","name_conflict"),
 (452,35):("1943-06-03","992","name_agrees"), (452,41):("1941-04-09","138","name_agrees"),
 (452,43):("1943-08-12","068","name_agrees"), (452,46):("1940-11-25","227","name_agrees"),
 (453,1):("1943-01-29","794","name_agrees"), (453,2):("1946-03-13","055","name_agrees"),
 (453,4):("1941-07-10","753","name_agrees"), (453,6):("1941-12-05","044","name_agrees"),
}
LITERAL={(452,33):1,(452,35):1,(452,40):10,(452,41):9,(452,42):9,(452,43):1,(452,45):1,
         (452,46):1,(453,2):3,(453,4):1}
OCCS={(452,35):("pierre-d-streit","b924"),(452,41):("william-c-strickland","b924"),
      (452,43):("robert-a-stricklin","b924"),(453,1):("charlie-e-stringer","b925"),
      (453,4):("horace-stringfellow","b925"),(453,6):("anthony-j-strobl","b925")}


def verify(db,archive):
    rows=db.execute("""
      SELECT s.source_page,s.source_row_number,s.display_name,coalesce(s.rank_raw,''),
             coalesce(s.notes_raw,''),s.archive_location,s.source_record_id,p.person_id,p.identity_status,
             s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,coalesce(s.serial_number_normalized,'')
      FROM source_records s JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
      WHERE s.box_number=? ORDER BY 1,2""",(BOX,)).fetchall()
    assert len(rows)==len({x[7] for x in rows})==28
    assert [x[:6] for x in rows]==[(pg,r,v[0],"Capt" if (pg,r)==(453,5) else "","","230/86/41/05")
                                   for pg,band in ROWS.items() for r,v in band.items()]
    assert all(x[8]==ROWS[x[0]][x[1]][1] for x in rows)
    keys={x[6:8]:x[:2] for x in rows}
    plans,diag=plan(db,452,453,True)
    assert {keys[k] for k in diag if k in keys}==set(PINS)|{(452,42)}
    assert all(not d["shared_identifier"] and (d["comparison_basis"]=="seven_digit_zero_padded_lead")==((keys[k])==(452,42))
               for k,d in diag.items() if k in keys)
    selected={n:[v for v in group if (v.source_record_id,v.person_id) in keys] for n,group in plans.items()}
    got={}
    for a in _verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]:
        pos=keys[a.source_record_id,a.person_id]
        assert pos not in got and a.card_layout==ENTRY
        got[pos]=(historical_entry_date(a.entry_date_code),a.occupation_code,a.alignment)
    assert got==PINS
    hit={}
    for start in range(0,len(rows),24):
        hit.update(scan_name_leads_bounded(archive,{x[:2]:NameProbe(tuple(_tokens(" ".join(filter(None,x[9:13])))),x[13],True)
                                                   for x in rows[start:start+24]}))
    assert not any(h.saturated for h in hit.values())
    assert {k:len(h.leads) for k,h in hit.items() if h.leads}==LITERAL


def documents(old,pg,p):
    idx,army,tech,_=official()
    lo,hi=min(ROWS[pg]),max(ROWS[pg])
    docs=[dict(index_doc(idx,p,pg,lo,BOX),locator=f"Printed p. {pg} rows {lo}–{hi}; Box 753"),
          dict(army,key=p+"army",locator="Box 753 exact, padded and literal comparisons; protected fields omitted"),
          dict(tech,key=p+"tech",locator="PDF images 44–46; Army intake dates, category and card layout")]
    inherited={
      452:{"codes":"army-codes-b924","hoover":"hoover-theophanes-strimenos-b924","deseret":"deseret-nicholas-strike-b924",
           "ahepa":"ahepa-nicholas-strike-b924","betekinto":"betekinto-stephen-streeter-b924"},
      453:{"codes":"army-codes-b925","nia":"nia-birger-stromsheim-b925","quantico":"quantico-harry-stritman-b925",
           "afsa":"afsa-harry-stritman-b925","art":"art-bin-tony-strobl-b925",
           "nps":"nps-instructing-for-dangerous-missions-batch031","herald":"prince-albert-daily-herald-stromholt-1941-10-15"},
    }
    docs.extend(dict(prior_item(old,"sources",key),key=p+k) for k,key in inherited[pg].items())
    new={
      452:[
       ("petras","https://real.mtak.hu/201098/1/the_many_lives_of_a_jesuit_freemason_and_philanthropist.pdf#page=80",
        "The Many Lives of a Jesuit, Freemason, and Philanthropist","Éva Petrás","Central European University Press","2023",
        "Printed p. 73, PDF image 80, note 39; cites RG 226 Entry 224 Box 752",C),
       ("cia","https://www.cia.gov/readingroom/docs/BISHOP%2C%20ROBERT%20%20VOL.%202_0030.pdf#page=23",
        "Interviews with Subject","Central Intelligence Agency","CIA Reading Room","1949-08-08",
        "PDF image 23, identifies Stephen Streeter as formerly OSS; no assignment dates",A),
       ("strimenos","https://hvr-tms2em.stanford.edu/internal/media/dispatcher/331532/full#page=10",
        "Supplementary Interim Report of OSS Personnel in the Mediterranean Theater","Office of Strategic Services",
        "Hoover Institution Library & Archives",None,"HIA-GOODFELLOW-4-A-9-5-3; PDF image 10, section XV",A),
       ("roster","https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=19",
        "Index to OSS personnel interviewed in the Mediterranean Theater","Office of Strategic Services",
        "Hoover Institution Library & Archives",None,"HIA-GOODFELLOW-4-A-9-10-7; PDF image 19, entry 534",A),
       ("leber","https://ahepahistory.org/History-of-the-Order-of-AHEPA-1922-1972-George-Leber/part-III-chapter-fifteen-the-sons-of-pericles.html",
        "The Sons of Pericles","George Leber","History of the Order of AHEPA","1972","Part III, chapter 15; early wartime service",B),
       ("fede","https://www.pressefederaliste.eu/IMG/pdf/no_198_-_fedechoses_septembre_2023.pdf#page=19",
        "Fédéchoses 198, September 2023",None,"Presse fédéraliste","2023-09",
        "PDF image 19; postwar Federal Union context, not an earlier employer",C),
      ],
      453:[
       ("byu","https://archives.lib.byu.edu/repositories/14/archival_objects/128167","Elden Stringfellow papers",None,
        "L. Tom Perry Special Collections, Brigham Young University",None,"MSS 2350 Series 8 File 1413; Box 67, Folder 20",B),
       ("mpl","https://upload.wikimedia.org/wikipedia/commons/d/d7/Minneapolis_Public_Library_Official_Bulletin_1941.pdf#page=93",
        "Minneapolis Public Library Official Bulletin, volume 31, no. 16","Minneapolis Public Library",
        "Hennepin County Library Digital Collections scan; Wikimedia Commons copy","1941-10-10",
        "Printed p. 2, PDF image 93; Northwest Book Show staff schedule for November 7",A),
       ("wilson","https://archive.org/details/sim_wilson-library-bulletin_1941-09_16_1/page/78/mode/1up",
        "Junior Librarians Section",None,"Wilson Library Bulletin; Internet Archive copy","1941-09",
        "Vol. 16, no. 1, printed p. 78; Minneapolis Public Library institutional affiliation and round-table officers",C),
       ("commence","https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01305/pdfa/01305-00013.pdf#page=82",
        "University of Minnesota commencement program, 1932","University of Minnesota",
        "Minnesota Historical Society, Gratia A. Countryman papers","1932","Printed p. 14, PDF image 82; forestry course candidates",A),
       ("regents","https://conservancy.umn.edu/server/api/core/bitstreams/01a49450-d3f1-4a1f-8ae8-957739590821/content#page=2",
        "Agricultural Committee minutes, May 25, 1932","University of Minnesota Board of Regents","University Digital Conservancy",
        "1932-05-25","Printed p. 162, PDF image 2; the forestry prize",A),
       ("ww2roster","https://worldwartwoveterans.org/wp-content/uploads/2021/09/Minnesota-American-Jews-in-World-War-Two-Volume-2.pdf#page=6",
        "American Jews in World War II: Minnesota roster",None,"World War II Veterans (digital copy)",None,
        "PDF image 6; Harry R. Stritman, first lieutenant, Minneapolis. Unit and service dates not given.",C),
       ("paper","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/5c606d42-9aaa-49e6-ab59-df5f09320a82/content#page=7",
        "Big Spring Daily Herald, August 31, 1942","Associated Press","Texas Tech University Southwest Collection","1942-08-31",
        "Printed p. 7; report from Charlotte identifies former Disney artists at Morris Field",C),
       ("auction","https://historical.ha.com/itm/autographs/artists/-tony-strobl-extensive-world-war-ii-archive-of-correspondence-original-illustrations-disney-comic-art-and-military-ephemera/a/32177-61436.s",
        "Tony Strobl: wartime correspondence and original papers",None,"Heritage Auctions",None,
        "Auction 32177, lot 61436; contextual inventory, including August and December 1942 letters",C),
       ("independent","https://www.the-independent.com/news/obituaries/birger-stromsheim-one-of-the-heroes-of-telemark-8420897.html",
        "Birger Stromsheim obituary",None,"The Independent","2012-12",
        "Biographical paragraph on work as a builder before the war",C),
      ],
    }
    docs.extend(source(p+k,url,title,author,pub,date,loc,q) for k,url,title,author,pub,date,loc,q in new[pg])
    return docs


def organizations(db,p,pg,old):
    org=[existing_org(db,p+"army-org",ARMY_ID)]
    if pg==452:
        org.append(existing_org(db,p+"guard","303bca21-1c88-5f42-b3c2-53cacc233a36"))
        org.append(prior_item(old,"organizations","sons-of-pericles-b924"))
        org.append(dict(key=p+"czech",canonical_name="Czechoslovak Army",historical_name="Czechoslovak Army",
                        organization_type="national military branch",sector="military",country="Czechoslovakia",
                        normalization_notes="Earlier affiliation as reported. No particular regiment or wartime successor is identified."))
    else:
        org.extend(prior_item(old,"organizations",k) for k in ("walt-disney-studios-b925","norwegian-independent-company-1-b925"))
        org.append(existing_org(db,p+"umn","a7d41a87-9f88-51a4-9eb3-fb8de0ce10a1"))
        for k,name,typ,sector in (("mpl-org","Minneapolis Public Library","municipal library","state_or_local_government"),
                                 ("ala","American Library Association","professional association","labor_nonprofit_and_religion")):
            org.append(dict(key=p+k,canonical_name=name,historical_name=name,organization_type=typ,sector=sector,
                            country="United States",normalization_notes="Historical organization as named in the 1941 sources; no current successor assumed."))
    return org


def roles(pg,r):
    if (pg,r) in {(452,35),(452,41),(452,43),(453,1),(453,4),(453,6)}:
        d=PINS[pg,r][0]
        early=d<"1942-06-13"
        return [result("army-org","U.S. Army","Army intake; first posting not established","military_assignment","high" if early else "medium",
                       A,"Exact intake date; not a posting",EARLY if early else OPEN,
                       f"The accepted Army card establishes intake on {d}.",
                       "The card does not establish the date civilian work ended or the date of an OSS assignment.",("army","tech"),start=d)]
    if (pg,r)==(452,30):
        return [result("czech","Czechoslovak Army","Reported lieutenant","military_assignment","medium",C,
                       "Reported before moving to the United States in 1940; individual dates unstated",
                       EARLY,"Petrás reports earlier Czechoslovak Army service for the man she identifies as Stephen Streeter.",
                       "The official memorandum corroborates the OSS name, not the earlier rank or period; the personnel box discrepancy remains.",
                       ("petras",),("cia","betekinto"))]
    if (pg,r)==(452,46):
        return [result("guard","Alabama National Guard","Army entry through the Alabama National Guard","military_assignment","confirmed",A,
                       "Month in interview and precise matching Army intake day",EARLY,
                       "The original interview documents entry through the Alabama National Guard in November 1940, agreeing with the matched intake card.",
                       "The evidence does not place him in a particular Guard unit immediately before OSS.",("strimenos","army"),start="1940-11-25")]
    if (pg,r)==(453,5):
        return [
            result("mpl-org","Minneapolis Public Library","Library staff member; grade unstated","employment","high",A,
                   "Named in September and October 1941; November exhibit duty scheduled; job endpoints unknown",EARLY,
                   "The library's original staff schedule and a contemporary professional bulletin independently associate Harry R Stritman with Minneapolis Public Library.",
                   "He is listed on an exhibit assignment. The records do not state the exact library job title or demonstrate that this was his last civilian role.",
                   ("mpl","wilson"),("ww2roster",),field="named",location=("Minneapolis","Minnesota","United States")),
            result("umn","University of Minnesota","Forestry student","student","high",A,
                   "Listed at 1932 commencement; dates of attendance not established",EARLY,
                   "The official commencement program lists Stritman under forestry, and the regents' minutes name him as a prize recipient.",
                   "Neither source places him on the university payroll or gives enrollment dates.",("commence","regents"),
                   location=(None,"Minnesota","United States")),
            result("ala","American Library Association Junior Members Round Table","Chairman of Junior Members Round Table","professional_affiliation","high",C,
                   "Named as an officer for 1941–1942, not an exact term or salary record",EARLY,
                   "The September 1941 trade journal names Stritman as chair of the professional round table.",
                   "Chair is the association office and is not his Minneapolis Public Library position.",("wilson",)),
        ]
    return []


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    out={}
    for pg,rows in ROWS.items():
        p=f"{P}p{pg}-"
        refs={452:{30:("petras","cia","betekinto"),35:("fede",),45:("deseret","ahepa","leber"),46:("hoover","strimenos","roster")},
              453:{3:("byu",),5:("mpl","wilson","commence","regents","ww2roster","quantico","afsa"),
                   6:("art","paper","auction"),9:("herald","nps"),10:("nia","independent")}}[pg]
        variants={(452,30):["Elemér Strasser"],(453,6):["Anthony Joseph Strobl","Tony Strobl"],
                  (453,10):["Birger Strømsheim","Birger Edvin Martin Strømsheim"]}
        cases={r:(v[0],BOX,v[2],v[3],v[4],v[5],variants.get((pg,r)),v[6],f"Box 753: {v[7]}",
                  ("army",*refs.get(r,()),*(("tech","codes") if (pg,r) in OCCS else ())),roles(pg,r)) for r,v in rows.items()}
        b=assemble(db,started,completed,documents(old,pg,p),organizations(db,p,pg,old),cases,prefix=p,page=pg,access_date=DATE,
                   reviewer="Before OSS Box 753: library records, military chronology and separate index filings")

        def amend(table,key,**updates):
            b[table].append(dict(prior_item(old,table,key),**updates))

        def cite(*keys,context=(),contradicts=()):
            return [dict(source_key=p+k) for k in keys]+[dict(source_key=p+k,support_type="context_only") for k in context]+[
                    dict(source_key=p+k,support_type="contradicts") for k in contradicts]

        def pid(r):
            return b["person_updates"][list(rows).index(r)]["person_id"]

        for (page,r),(stem,batch) in OCCS.items():
            if page!=pg:
                continue
            day=PINS[pg,r][0]
            timing=f"{day} dates intake, not the end of civilian work or enrollment."
            amend("affiliations",f"{stem}-occupation-{batch}",
                  relationship_type="student" if (pg,r)==(452,35) else "unknown",end_date=None,
                  employer_name_status=None,pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=timing)
            amend("claims",f"occupation-{stem}-{batch}",evidence_excerpt=None,temporal_assessment=timing,
                  sources=cite("army","codes",context=("tech",)))
        if pg==452:
            amend("claims","identity-stephen-streeter-b924",evidence_excerpt=None,evidence_paraphrase=STREETER,
                  identity_match_assessment=STREETER,match_notes=STREETER,sources=cite("petras","cia",context=("index","betekinto")))
            amend("affiliations","theophanes-strimenos-alabama-guard-b924",organization_key=p+"army-org",
                  organization_name_as_found="U.S. Army",role_title="U.S. Army service before OSS; final unit unstated",start_date="1940-11-25",
                  end_date=None,date_precision="Army entry November 25, 1940; assigned to OSS in September 1943; late Army posting not stated",
                  research_notes=STRIMENOS)
            amend("claims","immediate-theophanes-strimenos-guard-b924",
                  claim_text="Theophanes G Strimenos was assigned to OSS from U.S. Army service in September 1943.",
                  evidence_excerpt=None,evidence_paraphrase=STRIMENOS,temporal_assessment=STRIMENOS,
                  sources=cite("strimenos","army",context=("roster",)))
            amend("affiliations","theophanes-strimenos-cafe-b924",end_date=None,employer_name_status="unnamed",
                  date_precision="Work was prior to Army entry; no start date, last shift or café name stated",research_notes=STRIMENOS)
            amend("claims","civilian-theophanes-strimenos-cafe-b924",evidence_excerpt=None,evidence_paraphrase=STRIMENOS,
                  temporal_assessment="Confirmed earlier café work; November 1940 Army intake is not a work-end date.",
                  sources=cite("strimenos",context=("army","roster")))
            b["claims"].append(dict(key=p+"strike-service-conflict",person_id=pid(45),claim_type="identity",
                claim_text="Sources for the Nicholas L Strike candidate disagree about the order of Army and Navy service.",
                evidence_paraphrase=STRIKE,identity_match_assessment="The two sources concern a well-supported namesake; neither independently ties his wartime chronology to the index row.",
                temporal_assessment="The order of military reporting and any transition into OSS remain unverified.",source_quality=B,
                claim_confidence="conflicting",publication_status="conflicting",match_notes=STRIKE,
                sources=cite("leber",context=("army","ahepa"),contradicts=("deseret",))))
        else:
            amend("claims","identity-harry-r-stritman-candidate-b925",evidence_excerpt=None,
                  claim_text="The indexed Captain Harry R Stritman is a high-confidence match to the Minnesota library professional and wartime Army officer.",
                  evidence_paraphrase=STRITMAN,identity_match_assessment=STRITMAN,match_notes=STRITMAN,
                  temporal_assessment="Civilian staff evidence is dated in 1941; the Army assignment and transfer dates remain unstated.",
                  claim_confidence="high",publication_status="published",sources=cite("index","wilson","ww2roster",context=("mpl","quantico","commence")))
            amend("affiliations","anthony-strobl-disney-b925",end_date=None,
                  date_precision="December 1938 first assignment; entered the Army December 5, 1941; studio end day unstated",research_notes=STROBL)
            amend("claims","last-civilian-anthony-strobl-disney-b925",evidence_excerpt=None,evidence_paraphrase=STROBL,
                  match_notes=STROBL,temporal_assessment=STROBL,sources=cite("art","paper",context=("army","auction")))
            amend("affiliations","birger-stromsheim-contractor-b925",relationship_type="unknown",
                  organization_name_as_found=None,end_date=None,last_civilian_pre_service=False,
                  pre_oss_temporal_basis=EARLY,date_precision="Prewar construction occupation; exact dates unstated",
                  research_notes=STROMSHEIM)
            amend("claims","prewar-birger-stromsheim-contractor-b925",claim_type="occupation",
                  claim_text="The Birger Strømsheim candidate was reported as a builder or construction contractor before the war.",
                  evidence_excerpt=None,evidence_paraphrase=STROMSHEIM,temporal_assessment=STROMSHEIM,
                  match_notes=STROMSHEIM,sources=cite("nia","independent"))
            amend("affiliations","birger-stromsheim-nic1-b925",role_title="Reported Norwegian military service",end_date=None,
                  date_precision="Joined in 1941 according to the museum; no end date or OSS transfer",
                  research_notes=STROMSHEIM)
            amend("claims","wartime-birger-stromsheim-nic1-b925",evidence_excerpt=None,
                  claim_text="The museum documents the Birger Strømsheim candidate serving in Norwegian Independent Company 1.",
                  evidence_paraphrase=STROMSHEIM,temporal_assessment=STROMSHEIM,match_notes=STROMSHEIM,
                  sources=cite("nia",context=("independent",)))
        for r,u,a in zip(rows,b["person_updates"],b["research_attempts"],strict=True):
            v=rows[r]
            u["archival_review_priority"],=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
            a.update(query_text=f'"{v[0]}": p. {pg} row {r}; exact and variant context, bounded Army comparison, and dated pre-OSS work or service.',
                     query_variant_type="box753_documentary_review",rejection_reasons=v[6],
                     candidate_sources_rejected=int((pg==452 and r in {30,31,32,33,35,36,40,42,44,45}) or
                                                    (pg==453 and r in {2,3,5,7,9,10})))
        for k,v in b.items():
            if isinstance(v,list):
                out.setdefault(k,[]).extend(v)
            else:
                out[k]=v
    out["bundle_version"]=P+"v1"
    EvidenceBundle.model_validate(out)
    return out


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field,kind in (("database",Path),("army-zip",Path),("started",str),("completed",str),("output",Path)):
        parser.add_argument("--"+field,type=kind,required=field!="output",default=OUT if field=="output" else None)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_zip,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
