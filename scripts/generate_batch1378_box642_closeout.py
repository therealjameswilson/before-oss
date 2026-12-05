"""Review Box 642 without backdating occupations or conflating COI with OSS."""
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

P, DATE, BOX = "b1378-box642-", "2026-12-05", 642
OUT = ROOT / f"research/evidence-box642-closeout_batch-1378_{DATE}.json"
REVIEWER = "Before OSS: Box 642 documentary review"
H, U = "high_confidence", "unresolved"
EMP, CONFLICT = "verified_employer_found", "conflicting_sources"
EARLY, OPEN, BOUNDED = "documented_prewar", "temporal_relation_uncertain", "strongly_date_bounded"
REGULAR, RESERVE = "enlistment", "enlisted_reserve_corps"
RICHARDS = 39040
NOTES = {39030: "French", 39033: "also Cpl", 39042: "Record"}
RIC_ID = ("The federal COI staff list and dated OSS correspondence identify Atherton Richards in both agencies. "
          "The Hawaiʻi Cattlemen biography gives the complete name Joseph Atherton Richards and identifies the "
          "same Hawaiian executive, ranch co-founder and former Army officer.")
COI_TIME = ("The federal handbook and February 13, 1942 Treasury memorandum identify Richards as Deputy Coordinator. "
            "An August 8 memorandum is cataloged with his OSS affiliation. The agency chronology dates formal "
            "OSS creation to June 13, 1942, but is not a dated personnel transfer order.")
PINE_TIME = ("The FBI file summary names his presidency in its account of Donovan’s 1941 recruitment; the federal handbook "
             "then lists a distinct government position. Hawaiian Pineapple is the last civilian employer "
             "documented before that government assignment, not the immediate predecessor of formal OSS. "
             "The exact private-sector departure date remains unknown.")

# Source keys are reviewable evidence references, not a count of live queries.
ROWS = {
    39016: ("Andrew P Riccardi", "Pvt", H, TEMPORAL, (), "An exact Army intake card agrees with the index; code 666 does not identify any named workplace. Similar online names are not sufficient to supply one.", "Find a dated named employer and first assignment."),
    39017: ("Burton Rice", "", U, ARCHIVE, (), "The unranked name is not an independent tie to a biography or job.", "Find full signed name and a dated institutional or service marker."),
    39018: ("Earl C Rice", "T-3", H, TEMPORAL, (), "The exact card predates formal OSS. A code covering secondary-school teachers and principals does not name a district or distinguish the titles.", "Find school records and determine whether COI or another assignment intervened."),
    39019: ("Elizabeth Rice", "", U, ARCHIVE, (), "The unranked common name lacks a second marker for independent identity resolution.", "Compare the signed application and an independent career record."),
    39020: ("Jim L Rice", "Pvt", H, ARCHIVE, (), "The exact October 1945 card is after dissolution of OSS. No later occupation is projected backward.", "Locate an earlier service record and the original appointment."),
    39021: ("Judith C Rice", "Caf-2", U, ARCHIVE, (), "This civilian grade does not establish an earlier office or employer; the middle initial is not expanded.", "Find a signed appointment and previous job."),
    39022: ("Roy W Rice", "T/Sgt", H, TEMPORAL, (), "The exact August 1942 card gives a stock-clerk category but names no warehouse, store or employer.", "Find a dated local directory and verify the first OSS posting."),
    39023: ("Ruth M Rice", "Caf-5", U, ARCHIVE, (), "The grade and common name do not establish a role or preceding workplace.", "Find an appointment or signed work history with independent identifiers."),
    39024: ("Samuel P Rice Sr.", "Cpl", H, TEMPORAL, (), "The original suffix is retained; the exact Army card records a residual foremen category, not a firm.", "Locate the original work history and first OSS orders."),
    39025: ("William S Rice", "Pvt", H, TEMPORAL, (), "The exact February 1945 card records a residual managers-and-officials category. It does not establish an earlier named employer.", "Find prior employment by original personnel record rather than a namesake."),
    39026: ("Abraham Rich", "", U, ARCHIVE, (), "An unranked same-name result without independent service or career identifiers is insufficient.", "Check the signed personnel file for dates and employer."),
    39027: ("Alexander C Rich", "Pvt", U, ARCHIVE, (), "No exact Army card was found; similar spellings do not show identity or earlier work.", "Verify the exact protected field and branch on the original jacket."),
    39028: ("Charles F Rich", "P-2", U, ARCHIVE, (), "The printed civilian grade is not a profession or evidence of a previous federal office.", "Find an independent identity marker and appointment."),
    39029: ("Van B Rich", "Sgt", "conflicting", CONFLICT, (), "The protected field leads to an Army filing under a materially different name, dated after OSS. Its occupational entry is not attributed to this person.", "Compare the two signed records and verify the protected field."),
    39030: ("Vernon F Rich", "Pvt", H, TEMPORAL, (), "Exact-field Army intake is documented in 1943. The printed French note is retained without interpreting nationality, unit or civilian work; code 920 is not promoted to a title.", "Read the original note and seek an independent named employer."),
    39031: ("Andre L Richard", "2nd Lt", U, ARCHIVE, (), "The grade and printed spelling do not identify a specific commission or nationality.", "Find a dated commission or signed prior work statement."),
    39032: ("Daniel O Richard", "Sgt", U, ARCHIVE, (), "No exact Army card was found. Nearby variants are not merged.", "Check the original identifier and first assignment."),
    39033: ("Edward E Richard", "Pfc", H, TEMPORAL, (), "Exact Army intake dates to September 1940. Code 999 supplies no civilian occupation; the printed alternate grade does not date a posting.", "Seek named civilian work and the timing of later grade changes."),
    39034: ("Ellis F Richard", "Capt", U, ARCHIVE, (), "Rank alone does not establish an earlier branch assignment or civilian career.", "Obtain independent dated appointment or transfer evidence."),
    39035: ("Laurent Richard", "Cpl", H, TEMPORAL, (), "The exact entry documents a retail-management category, not a named shop, locality of work or nationality.", "Find the shop or company and verify entry-to-OSS dates."),
    39036: ("Raymond L Richard", "1st Sgt", H, ARCHIVE, (), "The exact 1946 Army card postdates OSS. Earlier occupations and assignments cannot be inferred from it.", "Find the earlier service history and first appointment."),
    39037: ("Robert J Richard", "Pfc", U, ARCHIVE, (), "The protected-field search returns no exact card. The common name lacks corroborating identifiers.", "Verify the original protected field, locality and earlier job."),
    39038: ("Stefano Richard", "Maj", U, ARCHIVE, (), "A distinctive printed name does not justify choosing an alternate surname, nationality or employer.", "Seek the exact signed name and initial appointment."),
    39039: ("Anthony J Richards", "M/Sgt", U, ARCHIVE, (), "A zero-padded comparison reaches a same-name 1940 card. That diagnostic does not authenticate the truncated printed field or independently identify this individual.", "Verify the full protected field and seek a second identifier before attributing the card."),
    RICHARDS: ("Atherton Richards", "Col", "confirmed", EMP, ("handbook", "treasury", "memo", "timeline", "fbi", "cia"), RIC_ID, "Look for actual payroll separation and the personnel transfer order; verify earlier start dates separately."),
    39041: ("Earl F Richards Jr.", "Pfc", H, TEMPORAL, (), "The exact card records Reserve enrollment, not activation. Its utility-service category does not identify a utility or a specific trade.", "Find actual activation and a named earlier employer."),
    39042: ("Eldred B Richards", "T-5", U, ARCHIVE, (), "A shortened-field diagnostic did not yield a card. The printed Record note alone does not identify a prior workplace.", "Read the original note and protected field."),
    39043: ("Franklin P Richards", "Pfc", H, TEMPORAL, (), "The card records Reserve enrollment and a general-office clerk category, not activation or the appointing firm.", "Identify the actual office and first active-duty orders."),
    39044: ("Frederick W Richards", "1st Lt", U, ARCHIVE, (), "A shortened-field comparison found no Army card. The first lieutenant grade alone does not establish the pre-OSS assignment.", "Check the protected field and original commission."),
    39045: ("Ira Richards", "Lt USNR", U, ARCHIVE, (), "The indexed Naval Reserve grade is not a dated commission or evidence of a preceding civilian job.", "Find an original commission date and civilian work history."),
    39046: ("James W Richards", "Sk 3/c", U, ARCHIVE, (), "The shortened Army comparison found no card; a Navy rating is not a civilian occupation or proof of a named prior posting.", "Find the Navy accession and orders."),
    39101: ("Joseph V Richards", "Cpl", H, TEMPORAL, (), "The exact July 1943 card records an accountants-and-auditors category but does not name a firm or distinguish the roles.", "Seek a contemporary employer record and orders."),
}
ARMY = {
    39016: ("030243", "666", None, None, REGULAR),
    39018: ("050642", "031", "Secondary-school teachers and principals", 171, REGULAR),
    39022: ("120842", "138", "Stock clerks", 178, REGULAR),
    39024: ("221243", "599", "Foremen, not elsewhere classified", 175, REGULAR),
    39025: ("280245", "097", "Managers and officials, not elsewhere classified", 177, REGULAR),
    39030: ("160443", "920", None, None, REGULAR),
    39033: ("210940", "999", None, None, REGULAR),
    39035: ("161242", "072", "Retail managers", 171, REGULAR),
    39041: ("051242", "553", "Telegraph, telephone and power line or service workers", 174, RESERVE),
    39043: ("150742", "105", "General office clerks", 171, RESERVE),
    39101: ("190743", "001", "Accountants and auditors", 170, REGULAR),
}
OTHER = {39020: ("name_agrees","201045","499",REGULAR), 39029: ("name_conflict","080746","137",REGULAR),
         39036: ("name_agrees","250946","010",REGULAR), 39039: ("name_agrees","220140","020",REGULAR)}
NO_HIT = {39027,39032,39037,39042,39044,39046}
SHORT = {39039,39042,39044,39046}
PRIOR = {39016:5, **{k:3 for k in range(39017,39024)}, 39101:2}
OLD = {39029:CONFLICT, RICHARDS:EMP}


def verify(db, file):
    rows = db.execute("""SELECT source_page*100+source_row_number,display_name,coalesce(rank_raw,''),
                         coalesce(notes_raw,''),archive_location FROM source_records WHERE box_number=? ORDER BY 1""",
                      (BOX,)).fetchall()
    assert rows == [(k,v[0],v[1],NOTES.get(k,""),"230/86/39/03") for k,v in ROWS.items()]
    cards = {100*r["page"]+r["row"]:r for r in compare(db,file,390,391,True,True)["rows"]
             if 100*r["page"]+r["row"] in ROWS}
    expected = dict(OTHER)
    expected.update({k:("name_agrees",d,c,lay) for k,(d,c,_,_,lay) in ARMY.items()})
    assert set(cards) == set(expected) | NO_HIT
    for k, card in cards.items():
        matched = [(r["name_alignment"],r["army_entry_date_code"],r["civilian_occupation_code"],r["private_card_context"]["layout"])
                   for r in card["matches"]]
        assert (card["comparison_basis"],card["shared_identifier"],matched) == (
            "seven_digit_zero_padded_lead" if k in SHORT else "exact_eight_digit",False,[expected[k]] if k in expected else []), k


def roles(k):
    if k == RICHARDS:
        return [
            result("coi","Coordinator of Information","Deputy Coordinator","government_assignment","high",A,
                   "COI tenure attested immediately before formal OSS creation in June 1942",BOUNDED,
                   "The federal handbook and the February 13 Treasury memorandum name Atherton Richards as Deputy Coordinator of Information.",COI_TIME,
                   ("handbook","treasury"),("memo","timeline"),end="1942-06",immediate=True),
            result("hotel","Territorial Hotel Company, Limited","Treasurer","professional_affiliation","confirmed",A,
                   "Signed as treasurer on December 29, 1928; term dates unknown",EARLY,
                   "Richards signed a 1928 agreement as treasurer of Territorial Hotel Company, Limited.",
                   "His signature establishes a dated corporate office, not its duration, compensation or employment by the hotel itself.",
                   ("hotel-agreement",),("habs",),location=("Honolulu","Territory of Hawaii","United States")),
            result("ranch","Kahua Ranch","Co-founder and financial backer","professional_affiliation","high",B,
                   "Co-founded in 1928; exact ownership and compensation dates unknown",EARLY,
                   "The ranch history names Richards and Ronald von Holt as co-founders; the preservation nomination attributes financial backing to Richards.",
                   "The nomination credits von Holt with operation of the ranch. Co-founding does not prove ranch management or employment.",
                   ("ranch-history","ranch-register"),location=(None,"Territory of Hawaii","United States"),start="1928"),
            result("wesleyan","Wesleyan University","Undergraduate student","student","high",B,
                   "Graduated in 1915 according to the institutional biography",EARLY,
                   "The Hawaiʻi Cattlemen biography identifies Joseph Atherton Richards as a 1915 Wesleyan graduate.",
                   "Education is not employment; no starting term or degree title is asserted.",("paniolo",),
                   end="1915",location=("Middletown","Connecticut","United States")),
            result("army","United States Army","Army officer during World War I","military_assignment","high",B,
                   "World War I; exact appointment and separation dates unknown",EARLY,
                   "The Hawaiʻi Cattlemen biography identifies Richards as a first lieutenant in World War I.",
                   "The Congressional Record provides full-name nomination context, not proof of a commissioned grade, unit or an effective date.",
                   ("paniolo",),("congress",)),
        ]
    if k not in ARMY:
        return []
    raw, code, label, pg, layout = ARMY[k]
    day = historical_entry_date(raw)
    reserve = layout == RESERVE
    earlier = day < "1942-06-13"
    role = "Enlisted Reserve Corps enrollment (activation unknown)" if reserve else "Army intake (unit unknown)"
    records = [result("army","U.S. Army",role,"military_assignment","high" if reserve or earlier else "medium",A,
                      "Exact recorded date",EARLY if earlier else OPEN,
                      f"The exact-field, same-name Army record dates {'Reserve enrollment' if reserve else 'intake'} to {day}.",
                      "This is not an initial OSS posting; Reserve enrollment does not establish activation.",
                      ("army","tech"),start=day)]
    if label:
        records.append(result(None,None,label+" (Army civilian category)","unknown","medium",A,
                              "Historical broad category recorded at intake or enrollment",EARLY if earlier else OPEN,
                              f"The Army card records civilian code {code}: {label}.",
                              "The category does not name a workplace, title, term or wage source.",("army",f"code-{pg}")))
    return records


def sources(prefix,page,old):
    idx,army,tech,codebook = official()
    first,last = (16,46) if page == 390 else (1,1)
    docs = [dict(index_doc(idx,prefix,page,first,BOX),locator=f"Printed p. {page}, rows {first}–{last}; Box 642"),
            dict(army,key=prefix+"army",locator=f"Box 642, p. {page}; protected fields withheld"),
            dict(tech,key=prefix+"tech",locator="Physical images 44–46; Army entry and Reserve layouts")]
    for pg in sorted({v[3] for k,v in ARMY.items() if k//100==page and v[3]}):
        docs.append(dict(codebook,key=prefix+f"code-{pg}",stable_url=codebook["stable_url"]+f"#page={pg}",
                         locator=f"Physical image {pg}; Army civilian category table"))
    if page == 391:
        return docs
    specs = (
        ("handbook","https://www.govinfo.gov/content/pkg/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f/pdf/GOVPUB-PR32_400-272047ac9380087c028e8ef11451a17f.pdf#page=71",
         "Office for Emergency Management: Handbook of Functions and Administration","Office for Emergency Management",
         "U.S. Government Printing Office; GovInfo","1942","Physical image 71; Coordinator of Information staff",A),
        ("treasury","https://upload.wikimedia.org/wikipedia/commons/3/39/Volume_496%2C_February_12_%E2%80%93_February_13%2C_1942_-_DPLA_-_56c86d66db5ba64d9002f03164bf29a5.pdf#page=161",
         "Treasury Department memorandum for the Secretary's files","W. N. Thompson",
         "Henry Morgenthau Jr. diaries, Franklin D. Roosevelt Presidential Library; public-domain facsimile","1942-02-13",
         "Volume 496, numbered p. 143; identifies Richards and his COI title at a dated meeting",A),
        ("memo","https://pq-static-content.proquest.com/collateral/media2/documents/11212.pdf#page=20",
         "Records of the War Department’s Judge Advocate General’s Office: World War II, guide",None,
         "University Publications of America / ProQuest",None,
         "Physical image 20, reel 1, frame 0184, entry 44. Guide identifies Richards as OSS; memorandum dated August 8, 1942.",B),
        ("timeline","https://www.archives.gov/research/military/ww2/oss/timeline","OSS Timeline",None,
         "National Archives",None,"June 13, 1942: formal OSS establishment; agency date, not individual orders",A),
        ("fbi","https://vault.fbi.gov/William%20J%20Donovan%20/William%20J%20Donovan%20Part%2002/at_download/file#page=16",
         "William J. Donovan, Part 2 of 7","Federal Bureau of Investigation","FBI Vault",None,
         "Physical image 16; FBI file summary describing the 1941 company presidency and Donovan association",A),
        ("hotel-agreement","https://data.capitol.hawaii.gov/sessions/session2008/Testimony/HB2323_TAC-WLH_LATE_02-11-08_.pdf#page=17",
         "Territorial Hotel Company, Limited: agreement signature page",
         "Territorial Hotel Company, Limited; Territory of Hawaii","Hawaii State Legislature, HB2323 testimony packet (2008 reproduction)",
         "1928-12-29","Physical image 17; company signature and printed corporate title",A),
        ("habs","https://tile.loc.gov/storage-services/master/pnp/habshaer/hi/hi1100/hi1141/data/hi1141data.pdf#page=4",
         "Charles Atherton House (HABS No. HI-611-B)","Dee Ruzicka","Historic American Buildings Survey / Library of Congress",
         "2021-04","Physical image 4, numbered p. 3; identifies Richards as an officer of the company that built the Royal Hawaiian Hotel",A),
        ("ranch-history","https://www.kahua-ranch.com/our-legacy.html","Kahua Ranch: Our Legacy","Kahua Ranch",
         "Kahua Ranch",None,"Opening history; Richards and von Holt founded the ranch in 1928",B),
        ("ranch-register","https://dlnr.hawaii.gov/shpd/files/2019/07/HI_Hawaii_RonaldKamehamehaokahaeHawaiivonHoltResidence_StateRegister_Revised_052019.pdf#page=11",
         "Ronald Kamehamehaokahae Hawaii von Holt Residence: National Register registration form",None,
         "Hawaii State Historic Preservation Division","2019-05","Physical image 11, section 8; distinguishes financial backing and ranch operations",B),
        ("paniolo","https://www.hicattle.org/paniolo-hall-of-fame/inductees/joseph-atherton-richards",
         "Joseph Atherton Richards","Hawaiʻi Cattlemen’s Council","Paniolo Hall of Fame",None,
         "Biographical entry; complete name, Wesleyan, World War I service, Hawaiian Pineapple and ranch",B),
        ("congress","https://www.govinfo.gov/content/pkg/GPO-CRECB-1918-pt2-v56/pdf/GPO-CRECB-1918-pt2-v56-12.pdf#page=39",
         "Congressional Record, volume 56, part 2","U.S. Senate","U.S. Government Printing Office; GovInfo",
         "1918-02-04","Printed p. 1641, nomination list; reports full name, not commissioning orders",A),
    )
    docs.extend(source(prefix+k,*v) for k,*v in specs)
    docs.append(dict(next(s for s in old["sources"] if s["key"]=="cia-donovan-history-atherton-b801")))
    return docs


def organizations(db,prefix,page):
    orgs = [existing_org(db,prefix+"army",ARMY_ID)]
    if page == 390:
        orgs.extend(existing_org(db,prefix+k,oid) for k,oid in (
            ("coi","7717ee63-f94b-59b6-a06e-5b0f44350338"),("wesleyan","5c5be7ce-b123-5389-9904-e6eb76c98cfe")))
        orgs.extend((
            dict(key=prefix+"hotel",canonical_name="Territorial Hotel Company, Limited",historical_name="Territorial Hotel Company, Limited",
                 organization_type="hotel company",sector="business_and_industry",city="Honolulu",state_or_region="Territory of Hawaii",
                 country="United States",normalization_notes="The corporation named in the agreement; not a substitution for a specific hotel."),
            dict(key=prefix+"ranch",canonical_name="Kahuā Ranch",historical_name="Kahua Ranch",aliases=["Kahua Ranch"],
                 organization_type="ranch",sector="business_and_industry",state_or_region="Territory of Hawaii",country="United States",
                 normalization_notes="The 1928 venture, not a modern successor. Retains the source spelling as found."),
        ))
    return orgs


def amend_pineapple(db,bundle,old):
    aff = next(a for a in old["affiliations"] if a["key"]=="atherton-richards-hawaiian-pineapple-b801")
    immediate, last = (next(c for c in old["claims"] if c.get("affiliation_key")==aff["key"]
                            and c["claim_type"]==kind)
                       for kind in ("immediate_pre_oss_affiliation","last_civilian_pre_service"))
    bundle["organizations"].append(existing_org(db,aff["organization_key"],"5ad573a8-d665-50de-ad3e-93179d842c27"))
    bundle["affiliations"].append(dict(aff,immediate_pre_oss=False,last_civilian_pre_service=True,
                                       pre_oss_temporal_basis=BOUNDED,research_notes=PINE_TIME))
    links = [dict(source_key=P+"390-fbi"),dict(source_key="cia-donovan-history-atherton-b801"),
             dict(source_key=P+"390-handbook",support_type="context_only")]
    # Keep the old stable claim ID as a superseded review entry, not a second public fact.
    bundle["claims"].append(dict(immediate,publication_status="rejected",evidence_excerpt=None,
           claim_text="Superseded: Hawaiian Pineapple preceded COI, not formal OSS directly.",
           evidence_paraphrase=PINE_TIME,temporal_assessment=PINE_TIME,match_notes=PINE_TIME,sources=links))
    bundle["claims"].append(dict(last,claim_text="Hawaiian Pineapple Company was the last documented civilian employer before Richards’s COI assignment.",
           evidence_excerpt=None,evidence_paraphrase=PINE_TIME,temporal_assessment=PINE_TIME,match_notes=PINE_TIME,sources=links))


def build(db,file,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Completion precedes start.")
    verify(db,file)
    old = json.loads((ROOT/"research/evidence-page390-rice-richards-review_batch-801_2026-10-14.json").read_text())
    out = {k:[] for k in ("sources","organizations","affiliations","claims","person_updates","research_attempts")}
    for page in (390,391):
        prefix = P+f"{page}-"
        cases = {}
        for k,(name,_,ident,status,refs,notes,action) in ROWS.items():
            if k//100 != page:
                continue
            refs = tuple("cia-donovan-history-atherton-b801" if r=="cia" else r for r in refs)
            checked = (*refs, "army") if k in ARMY or k in OTHER or k in NO_HIT else refs
            cases[k%100] = (name,BOX,OLD.get(k,ARCHIVE),PRIOR.get(k,1),ident,status,
                           ["Joseph Atherton Richards"] if k==RICHARDS else None,notes,"Box 642: "+action,checked,roles(k))
        part = assemble(db,started,completed,sources(prefix,page,old),organizations(db,prefix,page),cases,
                        prefix=prefix,reviewer=REVIEWER,page=page)
        for attempt in part["research_attempts"]:
            k = 100*page+int(attempt["key"].rsplit("-",1)[1])
            name,_,_,_,refs,notes,_ = ROWS[k]
            reviewed = (*refs,"army") if k in ARMY or k in OTHER or k in NO_HIT else refs
            attempt.update(query_text=f'Box 642 documentary review: "{name}"; '+("; ".join(reviewed) if reviewed else
                           "printed index and prior candidate assessment"),query_variant_type="box642_documentary_review",
                           rejection_reasons=notes,candidate_sources_rejected=int(k in OTHER))
        for u in part["person_updates"]:
            u["archival_review_priority"],u["manual_review_required"] = db.execute(
                "SELECT archival_review_priority,manual_review_required FROM person_entities WHERE person_id=?",
                (u["person_id"],)).fetchone()
        for k in out:
            out[k].extend(part[k])
    amend_pineapple(db,out,old)
    for d in out["sources"]:
        d["access_date"] = DATE if d["key"].startswith(P) else "2026-10-14"
    return dict(out,reviewer=REVIEWER,bundle_version=P+"v1")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database",type=Path,required=True)
    parser.add_argument("--army-zip",type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        data = build(db,args.army_zip,args.started,args.completed)
    EvidenceBundle.model_validate(data)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
