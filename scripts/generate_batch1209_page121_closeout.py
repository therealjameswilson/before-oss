"""Finish the page 121 source-inspection cohort without closing unanswered histories."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps

P = "b1209-p121-closeout-"
OUT = ROOT / "research/evidence-page121-closeout_batch-1209_2026-12-01.json"
ARCHIVE, REVIEW = "requires_archival_review", "needs_identity_review"
DISCOVERY = {13,14,32,34,38,39,41,42,43}
DUPLICATE = {28,38}

# Original, literal Army counts, disposition, query family, outcome, next step.
HOLDS = {
    1:("Richard H Doll",(8,0),REVIEW,"Army and wartime initialized-name discovery",
       "None of eight literal Army names records H.; none omits a middle marker. Related wartime and obituary results do not supply a separate link to this original.","Verify the signed H., first posting and an independently dated work or locality record."),
    2:("Emyt Dollan",(0,0),ARCHIVE,"original spelling and wartime search with Dolan as discovery variant",
       "The rendered index clearly prints Emyt Dollan. No literal Army name and no independent source establishes a different spelling, role or first posting.","Check the signed name or alias and first duty; preserve Emyt Dollan as printed."),
    3:("Miguel S Dolmau",(0,0),REVIEW,"literal name and Spanish spelling and period employment discovery",
       "The index prints Dolmau; no literal Army name was found. Related Spanish Dalmau and other same-given-name results do not corroborate this S. or a wartime posting.","Verify the signed surname, complete S. and jurisdiction before matching a dated workplace or military record."),
    5:("Paul A Dols",(1,1),REVIEW,"initialized Army, padded field and early work search",
       "The one literal Army name also gives A. but the padded comparison is negative. The initials and name alone do not prove which prior work belongs to this dossier.","Verify signed full A., field type and a separate dated locality or unit before applying an occupation."),
    7:("Joan H Doman",(0,0),ARCHIVE,"civilian wartime employment, initialized names and institutional searches",
       "No literal Army name. The neighboring Doman entries are separate filings and their surnames do not establish her identity, a relationship, or an earlier employer.","Find a signed first appointment and verify a separate wartime locality or earlier job using her own record."),
    12:("Joseph Domsicz",(0,0),ARCHIVE,"original spelling, variant discovery and exact Army field",
        "The printed Domsicz spelling was checked. Neither the exact comparison nor literal Army search returned a match; similar surnames are not signed variants.","Verify signed name and first duty and independently confirm the type of printed field."),
    13:("George W Donahue",(34,4),REVIEW,"Army census and dated Putnam press lead screen",
        "Four of 34 literal Army names give W. The 1940 and 1941 newspaper discovery pages and a postwar reference do not establish a second corroborating identifier or earlier job.","Compare signed full W. and an independent locality, posting and civilian record before adopting the Connecticut lead."),
    14:("Joseph H Donahue",(80,2),REVIEW,"first-lieutenant field, Army and Waterbury press discovery",
        "Two of 80 literal Army names give H. and two omit a middle marker. The padded comparison returned no hit. Period newspaper pages have not yielded a verified independent link to this lieutenant's original.","Confirm full H. and branch in a signed commission; require independent locality or dated assignment evidence."),
    20:("John L Donaughty",(0,0),ARCHIVE,"printed second lieutenant, exact surname and military roster discovery",
        "No literal Army name. Search results for similar military surnames do not link the indexed L. and second-lieutenant entry to a specified unit, commission date or earlier work.","Check signed name, commissioned branch and first dated duty, then a prior school or workplace."),
    21:("William H Doncett",(0,0),REVIEW,"original surname, variant search and Civil Service or military discovery",
        "The printed surname is Doncett. No literal Army entry or source independently links this filing to the differently spelled military and genealogical results.","Compare the signed full name against a second dated unit or location; do not substitute Doucett or Doucet from a search."),
    22:("Raymond P Dondlinger",(0,0),ARCHIVE,"Pfc record, Army exact-field and earlier employment discovery",
        "Neither the exact comparison nor literal Army name search returned a hit. Other Dondlinger service listings do not verify the printed P. or where he served before OSS.","Obtain the full P., signed early service record and a separately dated locality or employer."),
    25:("Anthony D'Onfrio",(0,0),REVIEW,"printed punctuation and wartime D'Onfrio, D'Onofrio and Donofrio discovery",
        "No literal Army name under the printed spelling. Similar military or civilian names do not establish that the indexed form is a spelling error or identify this dossier.","Read the signed family name and early assignment, then compare the spelling variants separately."),
    28:("George J Donish",(1,1),REVIEW,"two separate originals and prior Army name cohort",
        "One literal Army name gives J., but the nearby original with an exact field is a different filing. That comparison cannot be transferred to this ungraded record without the signed dossiers.","Preserve both originals and independently verify full J., locality and first assignment before deciding whether the filings describe one person."),
    32:("Jack H Donnell",(4,1),REVIEW,"initialized Army and Imperial Valley press discovery",
        "One of four literal Army records gives H. The July 1940 Imperial Valley lead is not independently tied to this filing. No evidence establishes the expansion of Jack or a prior job.","Find signed full H., a dated service posting and a separate early locality before attaching the press item."),
    34:("Lucia Donnelley",(0,0),REVIEW,"wartime press, Brazil name discovery and U.S. Treasury biographical record",
        "A U.S. Treasury release independently gives the uncommon Lucia Donnelley name in wartime biographical context. It documents no personal role or link to this OSS filing. The saved 1945 newspaper page is not verified as her own work.","Check the signed full name and first duty against contemporary personnel records; establish a role from evidence specific to her."),
    35:("Barbara Donnelly",(0,0),ARCHIVE,"exact wartime and civilian employment searches",
        "No literal Army name. Other Donnelly and broad OSS results do not give an independently linkable civilian appointment or occupation for this original.","Verify signed first appointment and a separately documented locality, school or employer."),
    38:("John L Donnelly",(174,5),REVIEW,"two same-name originals, common Army cohort and shared press leads",
        "Five of 174 literal Army names give L.; three omit a middle marker. There is no applicable exact field here. Some saved press pages also occur for row 37 and give no basis for assigning that row's Army affiliation to this filing.","Compare both signed dossiers, full L. and independent locality or unit; keep the two entities separate."),
    39:("Ralph W Donnelly",(7,0),REVIEW,"initialized Army, wartime and postwar press discovery",
        "None of seven literal Army names gives W. The saved Washington and Connecticut pages do not provide a verified assignment or prior workplace for this initialized person.","Verify signed W. and a separate 1940–1945 locality or service record before adopting a newspaper lead."),
    40:("Charles F Donnelly Jr.",(46,5),REVIEW,"Army counts, junior suffix and early civilian and service searches",
        "Five of 46 literal Army names give F. The printed junior suffix matters, but without a locality or date it does not resolve the common-name roster results.","Confirm the suffix, full F. and two corroborating identifiers from independent employment or service evidence."),
    41:("John F Donohue",(103,13),REVIEW,"captain grade, Army, padded field and Imperial Valley press discovery",
        "Thirteen of 103 literal Army names give F.; three omit a middle marker. No padded match was found, and saved newspapers also appear for John J. Donohue. Neither captain's branch nor earlier job is verified by those results.","Check the signed full F., branch and dated unit before attaching an earlier workplace; keep the two Donohue entries separate."),
    42:("John J Donohue",(103,31),REVIEW,"Army, period press overlap and occupation discovery",
        "Thirty-one of 103 literal Army names give J. Saved press results overlap with John F. Donohue and do not distinguish the two filings or establish an earlier role.","Require signed name and two corroborating markers in separate dated local or service records."),
    43:("Joseph A Donohue",(49,6),REVIEW,"Army, padded field and temporal screen of Washington press",
        "Six of 49 literal Army names give A. and the padded comparison returned no match. Two Washington newspaper discovery pages are postwar and provide no verified earlier work.","Find signed full A. and corroborate an early locality or assignment independent of the postwar lead."),
    44:("Phyllis M Donohue",(0,0),ARCHIVE,"civilian wartime work and initialized employment searches",
        "No literal Army entry. None of the contemporary or later same-surname discovery independently identifies this original or a dated wartime appointment.","Find signed M., earliest agency or role and a continuous earlier work chronology from her own records."),
}


def build(db, comparison, census, started, completed):
    expected = HOLDS.keys() | {4,9,11}
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,121) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use the pinned page 121 comparisons and ordered timestamps.")
    pending = select_gaps(db,page=121,limit=50)
    if pending["people_matching"] != len(expected) or {r["row_in_page"] for r in pending["people"]} != expected:
        raise ValueError("Page 121 review baseline changed; do not replace another review.")
    compared = {r["row"]:(r["comparison_basis"], len(r["matches"])) for r in comparison["rows"]
                if r["page"]==121 and r["row"] in expected}
    short = ("seven_digit_zero_padded_lead",0)
    exact = ("exact_eight_digit",0)
    if compared != {5:short,12:exact,14:short,22:exact,41:short,43:short}:
        raise ValueError("Recheck applicable Army comparison fields.")
    for row in expected:
        prior = db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
          JOIN person_source_links l USING(source_record_id) JOIN research_attempts a USING(person_id)
          WHERE s.source_page=121 AND s.source_row_number=? ORDER BY a.attempt_number""",(row,)).fetchall()
        expected_attempt = ("loc", "candidate_found" if row in DISCOVERY else "no_result",0)
        expected_prior = [("cia","no_result",0),("loc","no_result",0),expected_attempt] if row==9 else [expected_attempt]
        if prior != expected_prior:
            raise ValueError(f"Recheck prior recorded discovery at 121/{row}.")
        literal = census["counts_by_printed_row"][str(row)]
        if (sum(literal.values()),literal.get("middle_agrees",0)) != (HOLDS[row][1] if row in HOLDS else (1,1) if row==9 else (0,0)):
            raise ValueError(f"Recheck the literal Army name scope at 121/{row}.")
    index, army, *_ = official()
    docs = [
        dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=121",archival_identifier="RG 226, Entry A1-224, Boxes 192–193",
             locator="Printed PDF page 121; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal name cohort and applicable exact or padded page 121 comparisons"),
        dict(source(P+"dolowitz","https://www.archives.gov/files/research/jfk/releases/104-10165-10120.pdf#page=108",
            "Office of Strategic Services: Battle Participation Awards", "Office of Strategic Services","National Archives and Records Administration",None,
            "PDF image 108, entry headed Grace Dolowitz, American civilian; wartime role in the SHAEF CI War Room, not an earlier employer",A),archival_identifier="104-10165-10120"),
        source(P+"dominis","https://www.lib.uchicago.edu/ead/pdf/century0913.pdf#page=14",
            "The Role of the Balkans in the Post-War Europe", "Mirko P. de Dominis", "University of Chicago Library, digital facsimile", "1934",
            "PDF image 14, byline and editorial note with the correspondent's occupation and May 24, 1934 radio broadcast",C),
        dict(source(P+"hoover","https://oac.cdlib.org/findaid/ark:/13030/kt000030m1",
            "Domke (Paul C.) audiovisual materials, 1936–1945", "Hoover Institution Library & Archives", "Online Archive of California",None,
            "Biographical summary: 1937–1939 Carleton College-in-China teaching and 1944–1945 U.S. Observer Mission",B),archival_identifier="Hoover Collection 78027"),
        source(P+"carleton","https://gouldguides.carleton.edu/dgah-resources", "Digital Arts and Humanities: Domke and Caton collection description",
            "Carleton College Archives", "Carleton College, Gould Library", None,
            "Collection description for the 1936–1939 photographs: Paul Cliff Domke, Carleton class of 1940, English teaching at Ming I Middle School",B),
        source(P+"treasury","https://fraser.stlouisfed.org/files/docs/publications/treaspr/treasury_pressreleases_volume0124.pdf#page=157",
            "Treasury Department press releases, volume 124", "U.S. Treasury Department", "Federal Reserve Bank of St. Louis, FRASER",None,
            "PDF image 157, biographical release gives Lucia Donnelley's name context, not a wartime agency role",A),
    ]
    organizations = [
        dict(supplied_organization(db,"ming-i","1f4571a9-ff3a-5478-a27d-b53d977f23ee","Ming I Middle School"),key=P+"ming-i"),
        dict(key=P+"carleton-college",canonical_name="Carleton College",historical_name="Carleton College",organization_type="college",
            sector="academia_and_research",city="Northfield",state_or_region="Minnesota",country="United States",
            normalization_notes="The 1940 class and Carleton-in-China sponsorship do not make the college Domke's employer."),
    ]
    cases = {}
    for row,(name,count,status,query,note,follow) in HOLDS.items():
        box=192 if row<=24 else 193
        old=REVIEW if row in DUPLICATE else "candidate_found" if row in DISCOVERY else "in_progress"
        cases[row]=(name,box,old,1,"ambiguous" if status==REVIEW else "unresolved",status,None,note,
                    f"Box {box}: {follow}",("army","treasury") if row==34 else ("army",),[])
    cases[4] = ("Grace B Dolowitz",192,"in_progress",1,"high_confidence",ARCHIVE,None,
        "The unusual full given and family names agree with the official OSS battle-participation table, which distinguishes Grace Dolowitz as an American civilian and names her wartime War Room desk role. The review supplies no dates or names for an earlier organization and does not infer a pre-OSS job from this wartime affiliation.",
        "Box 192: find the signed first OSS appointment and prior employer or training in the application. Keep the wartime SHAEF role out of pre-OSS analytics.",("army","dolowitz"),[])
    cases[9] = ("Mirko P Dominis",192,"in_progress",3,"probable",REVIEW,None,
        "The 1934 byline and editorial note name Mirko P. de Dominis. The distinctive given name, initial and surname match the indexed name apart from the particle. No observed signed wartime record independently links the newspaper correspondent to this ungraded filing.",
        "Box 192: compare the signed name, affiliation and earliest duty with the contemporary correspondent record. Find a masthead, press credentials or signed assignment naming an employer; do not treat CBS or the broadcast sponsor as the employer.",("army",),[
        result(None,None,"Newspaper correspondent (probable identity match)","unknown","medium",C,"Occupation reported for a May 24, 1934 appearance","documented_prewar",
               "A contemporary editorial note identified Mirko P. de Dominis as a Yugoslav newspaper correspondent when he gave a radio talk in May 1934.",
               "The broadcast clearly predates OSS. The editor does not name his newspaper or say that the network, station or sponsor employed him. The identity link is probable rather than independently confirmed.",
               ("dominis",),("index",)),
    ])
    cases[11] = ("Paul C Domke",192,"in_progress",1,"high_confidence","occupation_only_found",["Paul Cliff Domke"],
        "The Hoover collection identifies the exact initialized name with both the earlier China teaching and the 1944–1945 U.S. Observer Mission. Carleton's independent archive expands C. to Cliff and identifies the placement and class year. Their shared unusual personal name and China teaching make the link strong; neither institution proves his exact OSS appointment date.",
        "Box 192: find the signed pre-OSS Army and government assignment sequence and fellowship or school payroll terms. Do not use the later Foreign Service as an earlier employer.",("army",),[
        result("ming-i","Ming I Middle School","English teacher on a fellowship placement","professional_affiliation","high",B,
               "1937–1939 teaching per Hoover; dates of the specific placement not given","documented_prewar",
               "Carleton’s archive identifies Ming I Middle School as Domke’s English-teaching placement, and Hoover dates his Carleton College-in-China teaching to 1937–1939.",
               "Both accounts place the teaching before OSS formation. The school began in Fenyang and evacuated during this period; the appointment, pay terms and dates at individual sites are not established.",
               ("carleton","hoover"),("index",),start="1937",end="1939",location=(None,None,"China")),
        result("carleton-college","Carleton College","College student; class of 1940","student","high",B,"Class year recorded; duration unstated","documented_prewar",
               "Carleton identifies Paul Cliff Domke as a member of its class of 1940 and one of its Carleton-in-China representatives.",
               "The class year precedes OSS formation. Enrollment and fellowship selection are not evidence that Carleton was his payroll employer or last civilian affiliation.",
               ("carleton",),("index","hoover"),location=("Northfield","Minnesota","United States")),
    ])
    bundle = assemble(db,started,completed,docs,organizations,cases,prefix=P,page=121,
                      reviewer="Before OSS: page 121 original, Army census, archival records and period print")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update,attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row = int(attempt["key"].rsplit("-",1)[1])
        if row in HOLDS:
            attempt.update(query_text=f"p. 121/{row}, {HOLDS[row][0]}: {HOLDS[row][3]}",
                           rejection_reasons=HOLDS[row][4],query_variant_type="archival_and_identity_followup")
            update["archival_review_priority"] = "high" if HOLDS[row][2]==REVIEW else "medium"
        elif row==4:
            update.update(personnel_category="civilian_professional_or_administrative_grade",commissioned_officer=False)
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args = parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
