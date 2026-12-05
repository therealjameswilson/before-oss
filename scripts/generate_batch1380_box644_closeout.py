"""Box 644: preserve observed roles and hold a named newsroom lead until dated."""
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
from scripts.generate_batch1270_access_resolutions import index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, TEMPORAL, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID

DATE, BOX = "2026-12-05",644
P = "b1380-box644-"
OUT = ROOT / f"research/evidence-box644-closeout_batch-1380_{DATE}.json"
REVIEWER = "Before OSS: Box 644 documentary review"
H, U = "high_confidence","unresolved"
EMP, PRE, OCC, CF = "verified_employer_found","documented_prewar_employer_found","occupation_only_found","conflicting_sources"
EARLY, OPEN = "documented_prewar","temporal_relation_uncertain"
REG, RES = "enlistment","enlisted_reserve_corps"
RICKS, RIDGELY, RIEDEMAN, RIEFMAN, RIENT, FELIX = 39140,39204,39211,39213,39218,39219
NOTES = {39144:"Record",39145:"Record",39201:"Record",39204:"folder is",39205:"Record",39207:"Record",39217:"photogra"}
RICKS_ID = ("The Library of North Carolina biography identifies the distinctive Peirson Ricks as David Peirson "
            "Ricks and explicitly documents OSS employment; his high-school publication and UNC chapter report "
            "agree on the uncommon name and Winston-Salem connection.")
RIDGELY_ID = ("The 1917 federal register explicitly places attorney Harry S. Ridgely at Justice; 1925 and 1934 "
              "Supreme Court records corroborate the federal legal career. The literal name and civilian grade are "
              "consistent, but there is no direct personnel-file bridge to the wartime filing.")
RIENT_ID = ("The distinctive Gertrude Rient appears in the OSS index. Biographical and independent archival "
            "references document the names Rient Gangadharan and Rient Mansfield. The author's caption independently "
            "places the rare variant in 1930s language instruction; no first OSS order has been recovered.")
FELIX_ID = ("The 1939 directory and 1940 book coverage identify Felix Riesenberg Jr. as the San Francisco writer. "
            "The Maritime National Historical Park finding aid distinguishes his papers from those of his father. "
            "The 1947 maritime notice names his newsroom and earlier seafaring, but does not date either relative to OSS.")

ROWS = {
    RICKS:("Peirson Ricks","Caf-5",H,EMP,("ricks","school","fraternity","hanes"),RICKS_ID+" The last technical school and both advertising firms remain unnamed.","Request UNC collection 03989 or Hanes pp. 190–200 and the Box 644 employment statement; do not substitute a local school."),
    39141:("John G Riddell","S/Sgt",H,TEMPORAL,(),"Two matching bulk rows provide the same Reserve enrollment date and occupation category. They are one observation, not independent corroboration.","Verify activation, earlier workplace and first OSS orders."),
    39142:("Richard J Riddell","LtCol",U,ARCHIVE,(),"Rank and a common surname do not provide an independently dated commission or earlier assignment.","Find a dated unit and a second identifier."),
    39143:("John Gatlin Riddick","",U,ARCHIVE,(),"The complete middle name is preserved. Earlier local records of separate people named John Gatlin or Riddick do not substantiate this person's work.","Find an independent identity bridge and wartime or earlier institutional record."),
    39144:("James H Riddle","Pvt",H,TEMPORAL,(),"The exact Army card establishes January 1941 intake and a chauffeur and drivers category, not an employer. The index note reads Record.","Locate the Record item, dated initial posting and named workplace."),
    39145:("Sigrid F Riddle","Caf-5",U,ARCHIVE,(),"The civilian grade and literal Record note do not establish an earlier position or connect the filing to another Riddle row.","Read the Record item and an independent signed career statement."),
    39146:("Harry C Riddle Jr.","2nd Lt",U,ARCHIVE,(),"The printed suffix is retained. No independent military appointment or earlier employer for this exact filing has been verified.","Obtain full commission and prior assignment papers."),
    39201:("Carrie E Rider","Caf-3",U,ARCHIVE,(),"The civilian grade and Record note do not identify a previous institution or occupation.","Find the indexed Record item and dated appointments."),
    39202:("Donald L Rider","Capt",U,ARCHIVE,(),"The shortened-field comparison returned no Army card; the captain grade does not verify any earlier workplace or commission.","Confirm the original identifier and date of first assignment."),
    39203:("Earle E Ridgely","Pvt",U,ARCHIVE,(),"Neither a same-name search nor the adjacent surname supplies an independently anchored identity or prior job.","Find the signed full name and earlier employer."),
    RIDGELY:("Harry S Ridgely","P-3","probable",PRE,("federal1917","linder","hartzell"),RIDGELY_ID+" The clipped folder is note is not expanded.","Find signed file linkage and any later department or employment before OSS."),
    39205:("Carl E Ridgeway","Pvt",U,ARCHIVE,(),"The Record note does not identify an earlier unit or employer; the adjacent Ridgway surname is not merged.","Inspect the complete Record item and earlier work history."),
    39206:("Brian M Ridgway","",U,ARCHIVE,(),"The literal surname spelling and unranked filing do not independently identify a prior occupation.","Verify signed name, earliest wartime association and earlier employment."),
    39207:("Margaret E Ridings","Caf-3",U,ARCHIVE,(),"The index grade and Record notation do not disambiguate previous work among candidate names.","Obtain the Record item and an independent locality or appointment."),
    39208:("Dorothea M Ridlon","Caf-3",U,ARCHIVE,(),"The distinct complete name does not establish an earlier office, and other Dorothea filings remain separate.","Verify signed identity and previous affiliation."),
    39209:("Keunsung Rie","",U,ARCHIVE,(),"Alternative romanizations were treated as search leads only. No name expansion, nationality or affiliation is established by this row.","Find the original-language name, dates and institutional context."),
    39210:("Mary A Riedel","Caf-9",U,ARCHIVE,(),"The common name and civilian grade do not document a previous workplace.","Find a signed personnel statement and a second identifier."),
    RIEDEMAN:("Bernard J Riedeman","Pvt",H,ARCHIVE,("riedeman51","riedeman03"),"The exact protected field agrees on given name and initial but the Army surname omits a letter. The Indianapolis locality and adult age fit later same-name sources. The 1951 utility job is postwar and is not proof of earlier employment.","Check signed Reserve enrollment and the 1940–42 directories before transferring the occupation code or naming an employer."),
    39212:("Herman J Rief","Sgt",H,TEMPORAL,("rief55",),"Exact Army intake documents a beverage-production category. A same-name postwar lock-service listing is not assigned as wartime or earlier work.","Find a dated inventory, brewery staff record or other signed employment statement."),
    RIEFMAN:("Alfred Riefman","Capt","conflicting",CF,("reifman-senate",),"The transposed-surname filings share the protected field and captain grade. The Senate biography uses Reifman, not Riefman; compare both original jackets before transferring that confirmed biography or merging profiles.","Request Box 638 and 644 jackets with original authorizing signatures and assignments; retain both separately for now."),
    39214:("Richard E Riegel","Caf-7",U,ARCHIVE,(),"The civilian grade does not identify an earlier employer. Later directory results with a different middle initial are not assigned.","Seek a signed appointment and independently dated earlier employment."),
    39215:("Manek Riegelhaupt","","probable",OCC,("riegelhaupt-paper","riegelhaupt-archive"),"The reported refugee-period New York occupations remain qualified. Joseph Wulf's archive documents a later lawyer of the same rare name; it does not supply a pre-OSS law firm, employer or appointment date.","Identify signed alien or OSS application papers and check the date and employer of each earlier job."),
    39216:("Dorothea P Rieger","Caf-6",U,ARCHIVE,(),"A civilian grade and the literal name do not establish a previous office or an earlier payer.","Find signed name and any work-history materials."),
    39217:("Harry V Riehman","SP 1/c",U,ARCHIVE,(),"The clipped photogra note does not establish paid photography, an exact specialty or an earlier Navy post. Harry Richman's aviation accounts are not attributed here.","Check the complete photograph notation, separate rating and prior work."),
    RIENT:("Gertrude Rient","",H,PRE,("rient-bio","rient-jfk","rient-language"),RIENT_ID+" Retain the earlier Moscow embassy job but do not imply she went directly to OSS.","Verify the original Embassy personnel record and intervening employment between the Soviet departure and initial OSS assignment."),
    FELIX:("Felix Riesenberg Jr.","Caf-11",H,TEMPORAL,("riesenberg-oac","riesenberg1940","lookout","colcord"),FELIX_ID+" The named employer and merchant service are held out of public career timelines pending dates.","Request HDC0463 and the 1939–46 Colcord correspondence; find a dated newsroom roster or article and initial OSS appointment."),
    39220:("Elwood C Rieser","Pfc",H,TEMPORAL,(),"Exact April 1943 intake records a warehousing and handling category, not a named warehouse or company.","Seek a pre-service employer directory or signed application and first OSS date."),
}
ARMY = {39141:("020742","123","Messengers, errand workers and office assistants",171,RES),
        39144:("270141","736","Chauffeurs and drivers, bus, taxi, truck or tractor",174,REG),
        39212:("110143","803","Beverage-production occupations",173,REG),
        39220:("130443","788","Warehousing and handling occupations, not elsewhere classified",175,REG)}
OTHER={RIEDEMAN:("name_conflict","051042","678",RES)}
NO_HIT={39202}
OLD={RICKS:EMP,RIDGELY:PRE,RIEFMAN:CF,39215:OCC,RIENT:PRE,FELIX:OCC}


def verify(db,file):
    actual=db.execute("""SELECT source_page*100+source_row_number,display_name,coalesce(rank_raw,''),
       coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",(BOX,)).fetchall()
    assert actual==[(k,*v[:2],NOTES.get(k,""),"230/86/39/03") for k,v in ROWS.items()]
    assert db.execute("""SELECT count(distinct person_id) FROM source_records JOIN person_source_links USING(source_record_id)
                        WHERE box_number=?""",(BOX,)).fetchone()==(27,)
    assert db.execute("""SELECT count(distinct nullif(trim(serial_number_normalized),'')),count(*)
                        FROM source_records WHERE (source_page,source_row_number) IN ((387,34),(392,13))""").fetchone()==(1,2)
    cards={r["page"]*100+r["row"]:r for r in compare(db,file,391,392,True,True)["rows"]
           if r["page"]*100+r["row"] in ROWS}
    expected=dict(OTHER)
    expected.update({k:("name_agrees",d,c,l) for k,(d,c,_,_,l) in ARMY.items()})
    assert set(cards)==set(expected)|NO_HIT
    for k,r in cards.items():
        hits=[(x["name_alignment"],x["army_entry_date_code"],x["civilian_occupation_code"],x["private_card_context"]["layout"])
              for x in r["matches"]]
        assert (r["comparison_basis"],r["shared_identifier"],hits)==(
            "seven_digit_zero_padded_lead" if k in NO_HIT else "exact_eight_digit",False,
            [expected[k]]*(2 if k==39141 else 1) if k in expected else []),k


def roles(k):
    if k==RICKS:
        return [
            result("reynolds","Richard J. Reynolds High School","Student and art editor of the school publication",
                   "student","high",C,"Named on the school publication’s 1926 editorial staff",EARLY,
                   "The Black and Gold identifies Peirson Ricks, class of 1926, as its art editor.",
                   "This was a student role, not documented paid work.",("school",),("ricks",),
                   location=("Winston-Salem","North Carolina","United States")),
            result("unc","The University of North Carolina","Undergraduate and student publications contributor",
                   "student","high",B,"Biography reports 1926–27; a chapter report published in 1929 separately names him",EARLY,
                   "The Library of North Carolina biography documents UNC attendance and creative contributions while a student.",
                   "The chapter report corroborates campus participation but does not establish continuous enrollment or extend the degree dates.",
                   ("ricks",),("fraternity",),location=("Chapel Hill","North Carolina","United States")),
            result("yale","Yale University School of Fine Arts","Art student on a scholarship","student","medium",B,
                   "Reported during the cotton-mill years, before the 1936 advertising job",EARLY,
                   "The biography reports that Ricks attended Yale’s school of fine arts on scholarship.",
                   "No degree or paid school appointment is stated. The exact term could not be fixed.",("ricks",),
                   location=("New Haven","Connecticut","United States")),
            result(None,None,"Advertising copywriter","employment","high",B,
                   "About two years after the 1936–40 Philadelphia job, before the technical-school job",EARLY,
                   "The biography describes approximately two further years of advertising copywriting in New York.",
                   "No firm name or exact start or end date is stated. The later technical-school employment remains separately documented.",
                   ("ricks",),field="unnamed",location=("New York","New York","United States")),
        ]
    if k==RIDGELY:
        return [result("doj","Department of Justice","Attorney","employment","medium",A,
                "Listed in the 1917 register; represented the United States in 1925 and December 1934",EARLY,
                "The federal register places Harry S. Ridgely in the Office of the Assistant Attorney General. Supreme Court records show the same name on U.S. briefs in 1925 and 1934.",
                "These are dated snapshots, not a certified continuous term or a last employer before OSS. The indexed person's match is still probable.",
                ("federal1917","linder","hartzell"),field="named",location=("Washington","District of Columbia","United States"))]
    if k==RIENT:
        return [result(None,None,"German language instruction (reported)","professional_affiliation","medium",C,
                       "1930s context; exact terms and year not stated",EARLY,
                       "An author’s archival photo caption identifies Gertrude Ganghadharan as a German-language teacher in the 1930s.",
                       "A caption does not establish a paid job, a school, or institutional responsibility. Keep distinct from the documented Moscow embassy position.",
                       ("rient-language",),("rient-bio",))]
    if k==FELIX:
        return [
            result("news","San Francisco News","Shipping editor","employment","medium",C,
                   "Named in a May 1947 retrospective; exact term and OSS relation unknown",OPEN,
                   "The Seamen’s Church Institute periodical reports that Felix Riesenberg Jr. became shipping editor of the San Francisco News.",
                   "The 1939 directory calls him a writer but does not identify the newspaper. The 1947 notice does not date his newsroom tenure relative to OSS.",
                   ("lookout",),("riesenberg1940","riesenberg-oac","colcord"),field="named",
                   location=("San Francisco","California","United States")),
            result("merchant","American Merchant Marine","Merchant seafaring (vessel and role unverified)",
                   "professional_affiliation","medium",C,
                   "Four years reported retrospectively; no dates, shipping line or confirmed grades",OPEN,
                   "The Lookout reports merchant service before the newspaper position.",
                   "The periodical gives no dates, company, ship, signed engagement or wartime branch. Do not substitute the father’s service or assume this was a military posting.",
                   ("lookout",),("riesenberg-oac",)),
        ]
    if k not in ARMY:
        return []
    raw,code,label,pg,layout=ARMY[k]
    date=historical_entry_date(raw)
    reserve=layout==RES
    before=k==39144
    timing=("Two matching bulk rows describe the same Reserve enrollment. This does not date activation or initial OSS duty."
            if reserve else "Army intake is not the first OSS posting and does not identify a military unit.")
    return [
        result("army","U.S. Army","Enlisted Reserve Corps enrollment (activation unknown)" if reserve else "Army intake (unit unknown)",
               "military_assignment","high" if reserve or before else "medium",A,"Exact recorded date",EARLY if before else OPEN,
               f"The exact-field, same-name Army record dates {'Reserve enrollment' if reserve else 'intake'} to {date}.",
               timing,("army","tech"),start=date),
        result(None,None,label+" (Army civilian category)","unknown","medium",A,
               "Historical occupation category on the Army card",EARLY if before else OPEN,
               f"The Army card records civilian category {code}: {label}.",
               "This code groups occupations without naming a workplace, pay status, term or particular job assignment.",
               ("army",f"code-{pg}")),
    ]


def documents(prefix,page):
    idx,army,tech,codebook=official()
    start,last=(40,46) if page==391 else (1,20)
    docs=[dict(index_doc(idx,prefix,page,start,BOX),locator=f"Printed p. {page}, rows {start}–{last}; Box 644"),
          dict(army,key=prefix+"army",locator=f"Box 644, p. {page}; protected fields withheld"),
          dict(tech,key=prefix+"tech",locator="Physical images 44–46; Army intake and Reserve layouts")]
    for pg in sorted({v[3] for k,v in ARMY.items() if k//100==page}):
        docs.append(dict(codebook,key=prefix+f"code-{pg}",stable_url=codebook["stable_url"]+f"#page={pg}",
                         locator=f"Physical image {pg}; historical civilian category table"))
    if page==391:
        specs=(
            ("ricks","https://www.ncpedia.org/biography/ricks-david-peirson","Ricks, (David) Peirson","Richard Walser",
             "Dictionary of North Carolina Biography; Library of North Carolina","1994",
             "Biographical chronology; school, university, art study, advertising in Philadelphia and New York, and then technical school and OSS",B),
            ("school","https://upload.wikimedia.org/wikipedia/commons/9/97/The_black_and_gold_%28serial%29_%28IA_blackgoldserial15wins%29.pdf#page=32",
             "The Black and Gold",None,"Richard J. Reynolds High School; public-domain facsimile","1926",
             "Physical image 32; editorial staff lists Peirson Ricks, class of 1926, as Art Editor",C),
            ("fraternity","https://www.deltataudeltaarchive.com/wp-content/uploads/2011/11/1929-JAN_VOL-52_NO-2.pdf#page=59",
             "The Rainbow, vol. 52, no. 2, Gamma Omega report",None,"Delta Tau Delta","1929-01",
             "Physical image 59, University of North Carolina chapter; contemporary campus participation, not an enrollment register",C),
            ("hanes","https://www.dncr.nc.gov/html/nchr-master-list-1924-2024",
             "North Carolina Historical Review master list",None,"North Carolina Department of Natural and Cultural Resources",
             None,"Volume 51 (1974), spring: Frank Borden Hanes, Looking for Peirson Ricks; article pp. 190–200 still to inspect",B),
        )
    else:
        specs=(
            ("federal1917","https://www.govinfo.gov/content/pkg/GOVPUB-C3-798f33bfcf0bba1c186a92a68d6388c5/pdf/GOVPUB-C3-798f33bfcf0bba1c186a92a68d6388c5.pdf#page=79",
             "Official Register of the United States, 1917","U.S. Bureau of the Census","U.S. Government Publishing Office; GovInfo",
             "1917","Physical image 79; Department of Justice, Office of Assistant Attorney General; named attorney",A),
            ("linder","https://www.govinfo.gov/content/pkg/USREPORTS-268/pdf/USREPORTS-268.pdf#page=61",
             "Linder v. United States, 268 U.S. 5","Supreme Court of the United States","United States Reports; GovInfo",
             "1925","Physical image 61, counsel appearances; confirms Justice Department title",A),
            ("hartzell","https://www.govinfo.gov/content/pkg/USREPORTS-293/pdf/USREPORTS-293-BackMatter-2.pdf#page=29",
             "Hartzell v. United States, No. 501, petition entry","Supreme Court of the United States","United States Reports; GovInfo",
             "1934-12-03","Volume 293, back matter, No. 501; names Ridgely representing the United States",A),
            ("riedeman51","https://ldsgenealogy.com/IN/books/Polks-Indianapolis-Marion-County-Ind-city-directory-1951-part-405.htm",
             "Polk’s Indianapolis City Directory, 1951","R. L. Polk & Co.","Digitized directory transcript","1951",
             "Part 405, Bernard J. Riedeman; postwar compensation or employer cannot be attributed to earlier years",C),
            ("riedeman03","https://www.archindy.org/CRITERION/files/2003/pdfs/20030321.pdf#page=17",
             "The Criterion, March 21, 2003",None,"Archdiocese of Indianapolis","2003-03-21",
             "Image 17, death notice; full name, age and community context only",C),
            ("rief55","https://cdm16998.contentdm.oclc.org/digital/api/collection/p16998coll5/id/257211/download#page=1",
             "Williams Cincinnati Directory, 1955","Williams Directory Co.","Cincinnati & Hamilton County Public Library",
             "1955","Lock Service Co. entry; postwar context, not published as employment before OSS",C),
            ("reifman-senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1948-pt2/pdf/GPO-CRECB-1948-pt2-16.pdf#page=67",
             "Congressional Record: economic cooperation staff biographies","United States Senate","U.S. Government Publishing Office; GovInfo",
             "1948","Physical image 67, numbered p. 2674, Reifman; context for distinct Box 638 review, not proof of merger",A),
            ("riegelhaupt-paper","https://www.goodreads.com/author/show/3997.Thomas_Maier/blog?page=6",
             "Thomas Maier’s republished Newsday account","Thomas Maier","Newsday; author’s republication",
             None,"Biography paragraphs about refugee-era New York work; no employer names or appointment dates",C),
            ("riegelhaupt-archive","https://zentralarchiv-juden.de/bestaende/verschiedenes/joseph-wulf/serie-b/verzeichnis/",
             "Joseph Wulf papers: Serie b",None,"Zentralarchiv zur Erforschung der Geschichte der Juden in Deutschland",None,
             "Items 318–319, correspondence identifies the later lawyer; 1957–66, not earlier employment",B),
            ("rient-bio","https://h1960.classes.harvard.edu/article.html?aid=835","Class of 1960 memorial biographical notice",
             None,"Harvard Class of 1960","2025","Paragraph identifying Gertrude Rient Gangadharan and Moscow Embassy work; republication not an independent witness",C),
            ("rient-jfk","https://static.jfklibrary.org/er82afwo5b2e2q3t23b2d7k818i55l1t.pdf#page=6",
             "Ramsey Clark oral history interview, RFK #4","Ramsey Clark","John F. Kennedy Presidential Library",
             "1970-07-28","Physical image 6 and index; alternate name only; unrelated recollections not used",A),
            ("rient-language","https://www.paulwilletts.com/2510485-bonus-pictures",
             "Rendezvous at the Russian Tea Rooms: supplementary photographs","Paul Willetts","Paul Willetts author site",None,
             "1930s dated caption identifies language instruction; no image reproduced, no payment or institution asserted",C),
            ("riesenberg-oac","https://oac.cdlib.org/findaid/ark:/13030/c86t0r16","Riesenberg family papers, HDC0463",
             None,"San Francisco Maritime National Historical Park / Online Archive of California","2015",
             "Biographical/historical and scope sections distinguish junior and senior; correspondence archived",A),
            ("riesenberg1940","https://www.newyorker.com/magazine/1940/12/14/1940-12-14-126-tny-cards-000004648",
             "For Christmas",None,"The New Yorker","1940-12-14","Books section; names Felix Riesenberg Jr. as author of Golden Gate",C),
            ("lookout","https://www.seamenschurch-archives.org/sci/archive/files/413b0d382792685e6d88279b1989aa70.pdf#page=13",
             "The Lookout: notice of Galapagos Bound","M.D.C. (signed initials)","Seamen’s Church Institute of New York",
             "1947-05","Physical image 13; retrospectively names seafaring and the newspaper, without dates",C),
            ("colcord","https://penobscotmarinemuseum.org/wp-content/uploads/2021/03/PMM-29-Colcord-interim-2015.pdf#page=41",
             "Colcord collection interim finding aid, PMM 29",None,"Penobscot Marine Museum","2015",
             "Physical image 41, Felix Riesenberg Jr. correspondence, 1939–46; archival lead, not letters inspected",B),
        )
    docs.extend(source(prefix+k,*v) for k,*v in specs)
    return docs


def organizations(db,prefix,page):
    keys=[("army",ARMY_ID)]
    if page==391:
        keys.append(("unc","9cc015ac-3491-56a3-aa28-f56963885d3c"))
    else:
        keys.extend((("doj","9e3f0482-04d1-5745-ac04-4ed0d5132090"),
                     ("news","4c82fbd2-c07d-5b8c-a546-09803d0e5f58"),("merchant","c8434b7a-9819-52c3-bcc7-6456321480da")))
    orgs=[existing_org(db,prefix+k,oid) for k,oid in keys]
    if page==391:
        orgs.extend((
            dict(key=prefix+"reynolds",canonical_name="Richard J. Reynolds High School",historical_name="Richard J. Reynolds High School",
                 organization_type="public secondary school",sector="academia_and_research",city="Winston-Salem",
                 state_or_region="North Carolina",country="United States",
                 normalization_notes="School name in the contemporary student publication."),
            dict(key=prefix+"yale",canonical_name="Yale University School of Fine Arts",historical_name="Yale University School of Fine Arts",
                 organization_type="university school of art",sector="academia_and_research",city="New Haven",
                 state_or_region="Connecticut",country="United States",
                 normalization_notes="Retain the historical school name in the cited biography, not a modern successor name."),
        ))
    return orgs


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    bundle={k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    variants={RICKS:["David Peirson Ricks"],RIENT:["Gertrude Rient Gangadharan","Gertrude Rient Mansfield"]}
    for page in (391,392):
        prefix=P+f"{page}-"
        cases={}
        for k,(name,_,ident,status,refs,notes,action) in ROWS.items():
            if k//100!=page:
                continue
            checked=(*refs,"army") if k in ARMY or k in OTHER or k in NO_HIT else refs
            cases[k%100]=(name,BOX,OLD.get(k,ARCHIVE),1 if page==391 else 5,ident,status,variants.get(k),
                           notes,"Box 644: "+action,checked,roles(k))
        part=assemble(db,started,completed,documents(prefix,page),organizations(db,prefix,page),cases,
                      prefix=prefix,reviewer=REVIEWER,page=page)
        for a in part["research_attempts"]:
            row=int(a["key"].rsplit("-",1)[1])
            k=page*100+row
            name,_,_,_,_,notes,_=ROWS[k]
            checked=cases[row][8]
            a.update(query_text=f'Box 644 documentary review: "{name}"; '+("; ".join(checked) if checked else
                     "printed index and prior candidate assessment"),query_variant_type="box644_documentary_review",
                     rejection_reasons=notes,candidate_sources_rejected=int(k in (39143,RIEDEMAN,39212,RIEFMAN,39214,39217)))
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"]=db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        for key in bundle:
            bundle[key].extend(part[key])
    # Refine the existing qualified attorney observation without duplicating it.
    old,=[a for a in bundle["affiliations"] if a["key"]==P+"392-4-1"]
    claim,=[c for c in bundle["claims"] if c["affiliation_key"]==old["key"]]
    old["key"]="harry-ridgely-doj-b804"
    claim.update(key="harry-ridgely-doj-occupation-b804",affiliation_key=old["key"])
    # Named roles with undated relation to OSS belong in review, not public claims.
    leads={P+f"392-19-{i}" for i in (1,2)}
    for a in bundle["affiliations"]:
        if a["key"] in leads:
            a["publication_status"]="needs_review"
    for c in bundle["claims"]:
        if c["affiliation_key"] in leads:
            c["publication_status"]="needs_review"
    for d in bundle["sources"]:
        d["access_date"]=DATE
    return dict(bundle,reviewer=REVIEWER,bundle_version=P+"v1")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data=build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
