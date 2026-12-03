"""Box 562: distinguish Army entry and earlier work from documented OSS duty."""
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
from scripts.generate_batch1276_box527_recheck import ARCHIVE, C, HQ, IDENTITY, OCCUPATION, OLD, TEMPORAL, Case, existing_org
from scripts.generate_batch1286_box547_recheck import REGISTER

DATE = "2026-12-02"
OUT = ROOT / f"research/evidence-box562-recheck_batch-1298_{DATE}.json"
BOX, LOCATION = 562, "230/86/37/06"
ARMY_ID = "28a26f92-78af-5a1a-9c09-a843eb5975b4"
RESERVE_ID = "22e40bd6-d828-55e5-a17b-ea489758709a"
NOBLE, NOIA, NONNI = (343,39), (344,5), (344,16)
NOBLE_REPORT = "https://www.javadc.org/java/docs/1945-03-15%20OSSSU%20Detachment%20101%20Promotions%20and%20Citations%20OCR%20P11_MA.pdf#page=10"
NOIA_ROSTER = "https://digital.library.unt.edu/ark:/67531/metadc2331674/m1/41/"
NOIA_VETERAN = "https://fitzpatrick.house.gov/_cache/files/a/6/a66c7bb7-275a-49e0-84a2-fd5aa3a09020/7300F8FCFDC32B0973D1A103B2D3A51385F87A1E4B5F0C336B739C527072EEC0.thomas-rossi-story.pdf#page=5"
NONNI_ROSTER = "https://www.libreresistance.com/wp-content/uploads/2018/05/List-Agents.pdf#page=4"
NONNI_RANK = "https://www.maquisdelain.org/archives_vdm/LA_VOIX_DU_MAQUIS-158.pdf#page=2"

CASES = {
    (343,36): Case("Frank Nobilo",(0,0,0),"unresolved",ARCHIVE,
        "The modern athlete namesake is not a wartime identification. Neither exact-name nor Frank/Franjo variant searches supplied the appointment, prior job or a contemporaneous identifying bridge.",
        "Request the signed name, earliest appointment and prior employer before selecting any spelling or national affiliation."),
    (343,37): Case("Arthur G Noble",(1,2,11),"ambiguous",IDENTITY,
        "The index prints Maj. The six-digit reference is not matched as an ordinary Army enlisted number. One Army literal band agrees on G and two omit it. Searchable 1945 Army Register text does not corroborate the name and protected field together.",
        "Check original officer orders, full signed name, branch and preceding assignment.",("register","hq")),
    (343,38): Case("J S Noble",(0,0,0),"unresolved",ARCHIVE,
        "The filing gives only J and S, with no rank or protected field. No given name was expanded, and the row is excluded from the literal full-given-name Army test.",
        "Obtain the signed full name and dated appointment before comparing external records."),
    (343,40): Case("Robert D Noble",(3,3,62),"ambiguous",IDENTITY,
        "The print reads 2nd lt. A padded Army comparison returned no hit, and Navy lieutenant namesakes cannot be equated with this filing by name. Searchable 1945 Army Register text supplies no matching name and protected field.",
        "Verify the original commission, branch, full name and preceding role.",("register","hq")),
    (343,45): Case("James A Noel",(4,2,19),"ambiguous",IDENTITY,
        "The filing is unranked and has no protected reference. Earlier vice-consul and later federal-worker leads are not independently linked to this filing. Four literal Army entries align on A and two omit it.",
        "Check the signed name and dated hiring or transfer papers; do not attribute the diplomatic posting without a bridge."),
    (344,1): Case("Lillian B Noel",(0,0,0),"unresolved",ARCHIVE,
        "The first row of the page is Lillian B Noel, not the preceding James Noel filing. Civilian namesakes do not establish her wartime appointment or dated workplace.",
        "Request the signed full name, earliest hiring form and preceding named workplace."),
    (344,7): Case("Paul F Nolan",(4,0,14),"ambiguous",IDENTITY,
        "The printed 1st Lt and original short protected field are preserved. Padding the field gave no hit. Neither a Navy namesake nor four compatible literal Army name records supply independent exact-person linkage. Searchable 1945 Army Register text supplies no concordant field.",
        "Request signed commission and original reference; establish the branch and chronology before using a namesake's work.",("register","hq")),
    (344,10): Case("William F Nolan",(18,6,125),"ambiguous",IDENTITY,
        "The print reads Maj. The six-digit field was not padded to an enlisted identifier. The searchable 1945 Army Register text does not confirm the field and name, and a later author namesake is not a credible wartime officer.",
        "Request the signed commission, branch, branch-specific reference, and preceding orders.",("register","hq")),
    (344,11): Case("Arta Nolino",(0,0,0),"unresolved",ARCHIVE,
        "The print reads Arta Nolino, with no rank or protected reference. Exact and spelling-variant leads do not establish a dated posting or work.",
        "Request signed given and family spellings, earliest appointment and predecessor."),
    (344,12): Case("Charles G Nollet",(0,0,0),"unresolved",ARCHIVE,
        "The printed Nollet and G are intact. Wartime newspaper co-hits with other Nollets do not give an exact person, original assignment and pre-OSS workplace.",
        "Verify the signed middle name and dated first appointment before naming a workplace."),
    (344,13): Case("Lily T Noma",(0,0,0),"unresolved",ARCHIVE,
        "The line is unranked and unnumbered. A modern same-name result and unrelated names from wartime collections are not this indexed person.",
        "Check signed full name, recorded aliases, first appointment and earlier work."),
    (344,15): Case("Yasuichi T Nomura",(0,0,0),"unresolved",ARCHIVE,
        "The five-digit protected field is not an eligible ordinary Army-enlistment field; its purpose is unestablished. Diplomatic namesakes and sources with Yasuichi and Nomura on different rows do not identify this person.",
        "Ask the archive what the protected field refers to and verify signed name and dated position before matching."),
    NONNI: Case("Louis A Nonni",(1,0,0),"high_confidence",ARCHIVE,
        "An association roster identifies U.S. OSS radio operator Louis Antoine Nonni and an independent Maquis account corroborates the distinctive name, lieutenant rank and July 1944 assignment. These identify wartime activity, not an immediate predecessor. A same-initial August 1942 Army lead uses a different protected field and is not linked to the commission.",
        "Check the original commission and orders to bridge August 1942 Army entry, the undated Camp Ritchie roster lead, and the first OSS assignment.",("nonni-roster","nonni-rank","ritchie","register")),
    (344,17): Case("Henry P Nooe",(0,0,0),"ambiguous",IDENTITY,
        "The 1949 Kinston city directory is postwar and does not establish an OSS link. A separate Army Signal Corps biographical article names Henry R. Nooe, not Henry P.; its career is not assigned to the index row.",
        "Verify signed middle name and 1942–45 locality, then compare an appropriately dated directory.",("kinston","redbank")),
    (344,18): Case("Ruth P Noon",(0,0,0),"unresolved",ARCHIVE,
        "Caf-4 is a grade, not an agency or occupation. Exact and variant directory results did not match grade and wartime appointment with a dated prior workplace.",
        "Request signed middle name, civilian hiring forms and earlier work history."),
    (344,19): Case("Sait Noor",(0,0,0),"unresolved",ARCHIVE,
        "The print reads Sait Noor with no rank or protected field. Alternative transcriptions such as Said Noor or Said Nur remain search leads; no region, origin or affiliation was assigned.",
        "Check signed spelling, appointment, and whether the file records alternative scripts or a documented alias."),
}

# Literal band, entry-date code, civilian category, manual image, gloss, card layout.
CARDS = {
    (343,35): ("Michael F Noah",(1,0,0),"110942","830",173,"Lumberman, raftsman, or woodchopper","enlistment"),
    NOBLE: ("Marshall H Noble",(1,0,0),"260542","902",174,"Automobile manufacturing occupation, not elsewhere classified","enlisted_reserve_corps"),
    (343,44): ("Deane A Noel",(1,0,0),"010543","101",171,"Bookkeeper or cashier, except bank cashier","enlistment"),
    NOIA: ("Joseph Noia",(1,0,0),"211042","839",173,"Manufacture of miscellaneous finished lumber products","enlistment"),
    (344,6): ("Loren A Nolan",(1,0,0),"280744","007",170,"Chemist, assayer, or metallurgist","enlistment"),
    (344,8): ("Richard G Nolan",(2,5,26),"061042","007",170,"Chemist, assayer, or metallurgist","enlisted_reserve_corps"),
    (344,9): ("Thomas A Nolan",(4,4,92),"070443","006",170,"Author, editor, or reporter","enlistment"),
    (344,14): ("Orestes M Nomico",(1,0,0),"300343","992",304,"Student","enlistment"),
    (344,23): ("Willard P Norberg",(1,0,0),"240842","992",304,"Student","enlisted_reserve_corps"),
}
PADDED = {(343,40),(344,7),NONNI}
INITIALS = (343,38)


def validate_baseline(db, archive):
    selected={(r["source_page"],r["source_row_number"]) for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
              if r["box_number"]==BOX}
    if selected!=CASES.keys()|CARDS.keys():
        raise ValueError("Review the 25 original Box 562 one-log dispositions.")
    fields={(r["page"],r["row"]):r for r in compare(db,archive,343,344,True,True)["rows"]
            if (r["page"],r["row"]) in selected}
    if fields.keys()!=CARDS.keys()|PADDED:
        raise ValueError("Recheck protected-field eligibility.")
    for k,f in fields.items():
        basis="seven_digit_zero_padded_lead" if k in PADDED else "exact_eight_digit"
        hits=[(m["name_alignment"],m["army_entry_date_code"],m["civilian_occupation_code"],m["private_card_context"]["layout"])
              for m in f["matches"]]
        expected=[("name_agrees",*CARDS[k][2:4],CARDS[k][6])] if k in CARDS else []
        if f["shared_identifier"] or f["comparison_basis"]!=basis or hits!=expected:
            raise ValueError(f"Recheck field comparison at {k}.")
    names=[]
    ranks={(343,37):"Maj",(343,40):"2nd lt",(344,5):"T-5",(344,7):"1st Lt",
           (344,10):"Maj",(344,16):"1st Lt",(344,18):"Caf-4"}
    for pg,r,l,f,m,loc,rank in db.execute("""SELECT source_page,source_row_number,last_name,first_name,middle_name_or_initial,
        archive_location,rank_raw FROM source_records WHERE box_number=?""",(BOX,)):
        k=pg,r
        if k in selected:
            if loc!=LOCATION or (k in ranks and rank!=ranks[k]):
                raise ValueError(f"Recheck printed location or grade at {k}.")
            names.append((k,l,f,m))
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as f:
        bands,n,sha=count_candidate_prefixes(names,f)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256) or bands.keys()!=selected-{INITIALS}:
        raise ValueError("Recheck pinned corpus and literal name-band selection.")
    for k,c in bands.items():
        observed=(c["middle_agrees"]+c["middle_not_required"],c["middle_absent"],c["middle_differs"])
        if observed!=(CARDS[k][1] if k in CARDS else CASES[k].counts):
            raise ValueError(f"Recheck literal name band at {k}.")


def prior(k):
    return 2 if k[0]==343 or k==(344,23) else 3


def page_bundle(db,page,started,completed):
    p=f"b1298-p{page}-"
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,p,page,35 if page==343 else 1,BOX),locator=f"Printed p. {page}; Box {BOX}, {LOCATION}"),
        dict(army,key=p+"army",locator="Pinned 9,200,232-record Army extract; layout-aware protected comparison and literal name bands"),
        dict(tech,key=p+"tech",locator="PDF images 44–46; enlistment/Enlisted Reserve Corps layouts and civilian occupation field"),
        source(p+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,
               "National Archives and Records Administration",None,"OSS creation on June 13, 1942",A),
        source(p+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"Box 100; list locators, not individual records",A),
        source(p+"register",REGISTER,"Official Army Register for 1945","Adjutant General, U.S. War Department",
               "Government Printing Office (Internet Archive scan)","1945","Searchable register text; absence is not proof of no commission",A),
    ]
    if page==343:
        docs.append(source(p+"noble-report",NOBLE_REPORT,"OSS Detachment 101: Promotions and Citations Report",
                           "Office of Strategic Services, Detachment 101","Japanese American Veterans Association",
                           "1945","PDF image 10, effective April 27; initialized name and agreeing protected reference",A))
    else:
        for k,url,title,creator,publisher,date,locator,quality in (
            ("noia-roster",NOIA_ROSTER,"OSS Italian Operational Group roster in the Edwin DuBose interview collection",
             None,"University of North Texas Libraries","1997","Image 41; appended roster names Joseph Noia in the wartime unit",B),
            ("noia-veteran",NOIA_VETERAN,"Gaetano Tom Rossi’s account and roster of the Italian Operational Group",
             "Gaetano Tom Rossi and Francesco N. Rossi","Office of U.S. Representative Brian Fitzpatrick",None,
             "PDF image 5; roster names T/5 Joseph Noia",C),
            ("nonni-roster",NONNI_ROSTER,"Special Operations Executive, French Section personnel roster",
             None,"Libre Résistance",None,"Image 4, row 319; full name Louis Antoine Nonni and American OSS affiliation, July 1944",C),
            ("nonni-rank",NONNI_RANK,"La Voix du Maquis, no. 158: Hommages",
             None,"Amis du Musée de la Résistance de Nantua",None,"Printed p. 2; Lieutenant Louis Nonni in July 1944",C),
            ("ritchie","https://www.theritchieboys.com/complete-roster/m-o-surnames","The Ritchie Boys: M–O surnames",
             None,"The Ritchie Boys",None,"Louis A. Nonni; previous compilation check only, current access unconfirmed",C),
            ("kinston","https://lib.digitalnc.org/record/25408/files/dirlenoir_003784_000001.pdf#page=192",
             "Hill’s Kinston City Directory, 1949","Hill Directory Company","DigitalNC","1949",
             "PDF image 192, printed p. 172; postwar exact-name lead, not a verified OSS identity",C),
            ("redbank","https://www.digifind-it.com/Redbank/data/newspapers/register/reg-1878-1969/1961/1961-11-09.pdf#page=29",
             "Red Bank Register: Nooe Given New Post at Fort Monmouth",None,"Red Bank Register","1961-11-09",
             "Image 29; reports career of Henry R. Nooe, not the indexed Henry P.",C),
        ):
            docs.append(source(p+k,url,title,creator,publisher,date,locator,quality))
    for img in sorted({c[4] for k,c in CARDS.items() if k[0]==page}):
        docs.append(dict(codes,key=p+f"code-{img}",stable_url=codes["stable_url"]+f"#page={img}",
                         locator=f"PDF image {img}; civilian occupation category"))

    cases={r:(c.name,BOX,OLD,prior((pg,r)),c.identity,c.status,["Louis Antoine Nonni"] if (pg,r)==NONNI else None,
              c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),[]) for (pg,r),c in CASES.items() if pg==page}
    for k,(name,_,entry,code,img,label,layout) in CARDS.items():
        pg,r=k
        if pg!=page:
            continue
        day=historical_entry_date(entry)
        early=k==NOBLE
        special=k==NOIA
        identity="confirmed" if early or special else "high_confidence"
        status=TEMPORAL if early or special else OCCUPATION
        card="Enlisted Reserve Corps entry" if layout=="enlisted_reserve_corps" else "Army enlistment"
        match=f"The indexed name and exact nonshared protected field match the {day} {card} record."
        refs=["army","tech","timeline",f"code-{img}"]
        context=["tech","timeline"]
        if early:
            match+=" The same protected reference and name also appear in the Detachment 101 promotion report."
            refs.append("noble-report")
            context.append("noble-report")
        if special:
            match+=" The later OSS roster and veteran's account independently match the indexed name and technician grade."
            refs.extend(["noia-roster","noia-veteran"])
            context.append("noia-roster")
        basis="documented_prewar" if early else "temporal_relation_uncertain"
        timing=("Recorded at Reserve Corps entry before the formal establishment of OSS; no named plant, exact duties, or last civilian job."
                if early else "The category names no workplace or school, exact dates of activity, or relationship to the first individual OSS assignment.")
        roles=[result(None,None,f"{label} (Army civilian category)","student" if code=="992" else "unknown",
                      "medium",A,f"Recorded {day}",basis,f"The matched Army card records civilian category {code}: {label.lower()}.",
                      timing,("army",f"code-{img}"),tuple(context))]
        if early:
            roles.insert(0,result("reserve-org","Enlisted Reserve Corps","Army Enlisted Reserve Corps entry","military_assignment",
                       "high",A,f"Reserve entry {day}; active reporting date and unit unknown","documented_prewar",
                       f"The Army card records Enlisted Reserve Corps entry on {day}.",
                       "The reserve event predates OSS's formal creation and the later documented Detachment 101 service. It is not an active-duty date, specific unit, or direct OSS transfer.",
                       ("army",),("tech","timeline","noble-report"),start=day,location=(None,None,"United States")))
        if special:
            roles.insert(0,result("army-org","United States Army","Army enlistment before documented OSS service",
                       "military_assignment","medium",A,f"Enlistment {day}; first OSS orders not located","temporal_relation_uncertain",
                       f"The Army record dates enlistment to {day}; independent rosters document Noia with the OSS later in the war.",
                       "Enlistment precedes the known 1944 service, but the original Army posting and sequence into OSS remain unverified.",
                       ("army",),("tech","noia-roster","noia-veteran"),start=day,location=(None,None,"United States")))
        follow=f"Box {BOX}: locate the first OSS appointment, intervening orders, and a signed statement naming the earlier civilian employer or school."
        cases[r]=(name,BOX,OLD,prior(k),identity,status,None,match,follow,tuple(refs),roles)
    orgs=[existing_org(db,p+"reserve-org",RESERVE_ID)] if page==343 else [existing_org(db,p+"army-org",ARMY_ID)]
    out=assemble(db,started,completed,docs,orgs,cases,
                 page=page,prefix=p,reviewer="Before OSS: Box 562 documentary review")
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[-1])
        k=page,r
        band=CARDS[k][1] if k in CARDS else CASES[k].counts
        note=("Initial-only given name, so excluded from the literal Army-name band." if k==INITIALS else
              f"Literal Army name band: {band[0]} compatible or initial not required, {band[1]} missing initial, {band[2]} differing initial. Records, not people.")
        a.update(query_text=f"{cases[r][0]}: original printed filing; protected reference and name-band checks; institutional, work and dated service leads.",
                 query_variant_type="single_log_disposition_manual_revisit",research_notes=note,
                 rejection_reasons=cases[r][7] if k in CASES else "No civilian institution, exact predecessor or transfer order established.")
        if k==NONNI:
            out["claims"].append(dict(key=p+"nonni-identity-claim",person_id=a["person_id"],claim_type="identity",
                claim_text="Wartime accounts identify Lieutenant Louis Antoine Nonni as an American OSS radio operator in France.",
                evidence_paraphrase="The French Section roster gives the fuller name and U.S. OSS affiliation; the Maquis account independently identifies his rank and July 1944 presence.",
                identity_match_assessment=cases[r][7],match_notes=cases[r][7],
                temporal_assessment="Evidence concerns wartime OSS service, not the date of first OSS employment or prior affiliation.",
                source_quality=C,claim_confidence="high",publication_status="published",
                sources=[dict(source_key=p+"nonni-roster"),dict(source_key=p+"nonni-rank"),dict(source_key=p+"index",support_type="context_only")]))
    return out


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("End precedes start.")
    db.execute("PRAGMA temp_store=MEMORY")
    validate_baseline(db,archive)
    out,right=(page_bundle(db,page,started,completed) for page in (343,344))
    out["bundle_version"]="b1298-box562-v1"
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
