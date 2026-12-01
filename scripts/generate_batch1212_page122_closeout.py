"""Save the remaining page 122 documentary and identity review outcomes."""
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

P = "b1212-p122-closeout-"
OUT = ROOT / "research/evidence-page122-closeout_batch-1212_2026-12-01.json"
I, R = "needs_identity_review", "requires_archival_review"
OLD_CANDIDATE = {5,16,22,37}

# Printed name, literal Army counts, disposition, discovery family, reason, next step.
HOLDS = {
    5:("Mary G Donovan",(5,0),I,"Army initialized names and saved Waterbury press discovery",
       "None of five literal Army names gives G. The 1946 Waterbury discovery page is postwar and no independently identified earlier work has been established. Keep the Mary A. Donovan filing separate.",
       "Find signed G., dated wartime status and an independent locality before assigning an earlier job."),
    7:("Philip W Donovan",(8,2),I,"Army initialized names, padded comparison and wartime work search",
       "Two of eight literal Army names give W.; a padded field comparison gives no hit. No signed spelling, unit or independently matching locality corroborates either candidate.",
       "Verify signed full W., field type and an independent earlier employer or unit."),
    10:("Rose V Donyo",(0,0),R,"literal Army, wartime civilian work and spelling variants",
        "No literal Army name. Variants and civilian discovery did not establish the initial V. and a separate locality or early wartime role for this filing.",
        "Check full signed V., original spelling and the first dated job or agency appointment."),
    11:("Mary R Donzella",(0,0),R,"literal Army, civilian work and institutional search",
        "No literal Army name. Search results also use Donzella as a given name; those hits do not belong to a verified Mary R. Donzella employment chronology.",
        "Recover signed R. and corroborate a separate dated locality, first appointment or personnel register."),
    13:("Cornelius L Doorn",(1,1),I,"literal Army, padded field, Dutch and English discovery",
        "One literal Army name agrees on L., but the padded comparison gives no hit. Dutch military and place-name results do not corroborate this name, nationality or work chronology.",
        "Verify signed full L., field type and an independent wartime assignment or workplace; do not add van or alter Cornelius without evidence."),
    14:("Roland W Dopspn",(0,0),I,"rendered spelling, Army comparison and Dopson as a discovery alias",
        "The index prints Dopspn. The literal name census and padded field comparison return no match. Dopson is a spelling hypothesis and not evidence of identity, rank or a job.",
        "Inspect the signed spelling and verify a second dated assignment or locality before treating Dopson as a documented variant."),
    16:("Joseph F Doran",(33,5),I,"literal Army and December 1942 Washington press discovery",
        "Five of 33 literal names give F. The December 1942 Evening Star discovery is not an independently verified match or evidence of a prior employer.",
        "Seek signed full F., a separately corroborated locality, and the first dated military or civilian posting."),
    22:("B M Dorin",None,I,"initials-only input and saved press lead date screen",
        "An initials-only given field is outside the literal Army census. One saved page is from 1854; the wartime print discovery does not establish expanded names or a first role.",
        "Request the complete signed name and identity or appointment documentation; do not expand either initial from search hits."),
    23:("Aurelio Dorio",(0,0),R,"Italian surname variants, wartime work and literal Army search",
        "No literal Army name. Related wartime and Italian surname results do not supply a signed alternate spelling, independent assignment or dated earlier occupation.",
        "Verify signed nationality, full name and first duty; compare a dated work source independently."),
    25:("Reuel Dorman",(1,0),I,"captain, literal Army, padded comparison and spelling review",
        "One literal Army name appears in the census. The padded comparison returned no hit, and the printed Capt. does not independently establish which branch or assignment belongs to the candidate.",
        "Find signed complete name, branch, dated commission or posting and a separate prior-locality record."),
    26:("William T Dorminy",(1,0),I,"initialized Army and dated civilian or military discovery",
        "The one literal Army entry does not agree on T. Other surname records do not prove identity or an earlier job.",
        "Verify signed T., first posting and a different dated locality or workplace before assigning an occupation."),
    27:("Olga J Dornblatt",(1,1),I,"Army initialized name and institutional newspaper index",
        "The sole literal Army name gives J. An institutional obituary index independently records the name Olga J. Dornblatt, but it supplies neither a wartime role nor a workplace and does not identify the signed OSS original.",
        "Check the underlying period newspaper or appointment record for independently matching full name and dated earlier employment."),
    28:("George H Dornish",(0,0),R,"captain grade, initialized service and Army search",
        "No literal Army name. Similar surnames and nearby Walter L. Dornish do not establish the printed H., branch, unit or earlier work.",
        "Obtain the signed captain’s appointment, first wartime unit and a separate dated civilian or service record."),
    29:("Walter L Dornish",(0,0),R,"initialized service and earlier occupation discovery",
        "No literal Army name. The adjacent captain George H. Dornish is a different filing; neither grade nor history can be transferred.",
        "Check the signed full L., a dated first appointment and an independently documented earlier workplace."),
    30:("Bernard Dorr",(1,0),I,"literal Army name and prewar and service discovery",
        "One literal Army name, no independently verified middle marker, and no applicable field comparison. Other Dorr records do not provide a dated earlier job for Bernard.",
        "Verify signed middle name or its absence, dated unit and separately recorded employer or locality."),
    33:("Albert A Dorrance",(2,1),I,"literal Army and Dorrance namesake screen",
        "One of two literal Army names gives A. The separately documented John T. Dorrance career cannot be used for Albert A., and no verified second detail identifies this candidate.",
        "Find signed full A., early locality and an independent dated workplace or unit."),
    35:("William T Dorrigan",(1,0),I,"literal Army, padded field and earlier work search",
        "One literal Army name gives a different middle marker. The padded comparison is negative and variants do not corroborate a dated role.",
        "Check signed full T., actual field type, and a distinctly matched wartime posting or employer."),
    36:("Frederick Dorset",(0,0),R,"literal Army, wartime name and place-name screen",
        "No literal Army result. Sources in which Dorset is a place or unit name do not establish personal identity or pre-OSS work.",
        "Find signed full name and first duty; use an independently documented locality or institutional record to check the identity."),
    37:("Harry A Dorsey",(15,0),I,"Army names and stored Washington and Imperial Valley press searches",
        "None of 15 literal Army entries gives A.; two omit a middle marker. The candidate wartime newspaper pages are not verified as one specifically corroborated person or earlier job.",
        "Verify signed full A., plus at least two corroborating identifiers independent of name."),
    39:("Robert A Dospil",(0,0),R,"literal Army, exact field, and spelling and employment discovery",
        "Both the literal Army census and the exact field comparison give no hit. Similar surnames have not been corroborated as spelling variants or shown to supply a dated earlier role.",
        "Verify original field type and signed spelling and find a separately supported dated assignment or civilian occupation."),
    42:("Harry G Dotson",(6,0),I,"Army initialized names and wartime and employment discovery",
        "None of six literal Army names gives G. Neither initial-less service search results nor unrelated Dotson records establish this subject's prior work.",
        "Confirm signed G. and a separate dated locality and unit or employer before transferring a work history."),
    44:("Joseph E Doucet",(9,3),I,"literal Army, post-OSS padded entry and occupation discovery",
        "Three of nine literal Army names give E.; two omit a middle marker. The candidate retrieved only by padding is dated October 31, 1945, after OSS dissolution. No earlier role transfers, and Victor I. Doucet is a separate filing.",
        "Find a dated pre-October 1945 service or occupation record with signed full E. and an independent corroborating locality."),
}


def build(db, comparison, census, started, completed):
    expected = HOLDS.keys() | {32}
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    ) != (*pin,122) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use the pinned page 122 comparison and ordered timestamps.")
    pending = select_gaps(db,page=122,limit=50)
    if pending["people_matching"] != len(expected) or {x["row_in_page"] for x in pending["people"]} != expected:
        raise ValueError("Do not overwrite a later source review or omit a remaining row.")
    compared = {r["row"]:(r["comparison_basis"],len(r["matches"])) for r in comparison["rows"]
                if r["page"]==122 and r["row"] in expected}
    short = "seven_digit_zero_padded_lead"
    if compared != {7:(short,0),13:(short,0),14:(short,0),25:(short,0),35:(short,0),39:("exact_eight_digit",0),44:(short,1)}:
        raise ValueError("Recheck applicable Army fields.")
    joseph, = (r for r in comparison["rows"] if (r["page"],r["row"]) == (122,44))
    hit, = joseph["matches"]
    if joseph["shared_identifier"] or (hit["name_alignment"],hit["army_entry_date_code"]) != ("name_agrees","311045"):
        raise ValueError("Recheck Joseph E. Doucet's padded-entry chronology.")
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=122",archival_identifier="RG 226, Entry A1-224, Boxes 194–196",
             locator="Printed p. 122; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal Army populations, one exact no-hit and applicable padded comparisons"),
        source(P+"dornblatt","https://jewishmuseummilwaukee.org/obituaries/page/5/?letter=d", "Wisconsin Jewish Chronicle Obituary Index",
               "Jewish Museum Milwaukee","Jewish Museum Milwaukee",None,"Olga J. Dornblatt alphabetical entry; discovery context only, no earlier role",B),
        dict(source(P+"yedek","https://nehrreview.com/sayi/92e8b3f3-7caf-4d00-9f55-00a85cf21008.pdf#page=142",
               "Marshall Planı Türkiye Misyon Şefi Russell Higginson Dorr’un Faaliyetleri", "Şahin Yedek", "Near East Historical Review 14, no. 2",
               "2024", "PDF image 142, opening of the career section: law practice, degrees, and change to OSS work; note 7 cites a 1996 obituary", C),
             archival_identifier="DOI 10.29228/nehrreview.78330"),
        source(P+"frus","https://history.state.gov/historicaldocuments/frus1951v05/d673",
               "Foreign Relations of the United States, 1951, volume V, document 673", "U.S. Department of State", "Office of the Historian",
               "1951", "Memorandum on Russell Dorr in his later Turkey mission; identification context only", A),
    ]
    cases = {}
    for row in expected:
        outcome = "candidate_found" if row in OLD_CANDIDATE else "no_result"
        prior = db.execute("""SELECT a.source_adapter,a.outcome,a.sources_reviewed FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN research_attempts a USING(person_id)
            WHERE s.source_page=122 AND s.source_row_number=?""",(row,)).fetchall()
        if prior != [("loc",outcome,0)]:
            raise ValueError(f"Recheck saved discovery attempts at 122/{row}.")
        values = census["counts_by_printed_row"].get(str(row))
        counts = None if values is None else (sum(values.values()),values.get("middle_agrees",0))
        if counts != (HOLDS[row][1] if row in HOLDS else (0,0)):
            raise ValueError(f"Recheck literal counts at 122/{row}.")
        if row==32:
            continue
        name,count,status,query,reason,follow = HOLDS[row]
        box = 194 if row<=23 else 195 if row<=41 else 196
        refs = ("army",) if count is not None else ()
        cases[row] = (name,box,"candidate_found" if row in OLD_CANDIDATE else "in_progress",1,
                      "ambiguous" if status==I else "unresolved",status,None,reason,f"Box {box}: {follow}",
                      refs+(("dornblatt",) if row==27 else ()),[])
    orgs = [
        dict(supplied_organization(db,"harvard","4b0261ed-1fe7-58cf-bbf3-c521c0b84164","Harvard College"),key=P+"harvard"),
        dict(supplied_organization(db,"columbia","56bd187a-c7a5-5c01-ab97-558ccb329534","Columbia Law School"),key=P+"columbia"),
    ]
    cases[32] = ("Russell H Dorr",195,"in_progress",1,"probable",I,None,
        "Yedek identifies the distinctive full name Russell Higginson Dorr with OSS and later aid administration in Turkey, corroborated in the official postwar memorandum. The 122/32 file prints Lt. but the inspected records do not independently verify the grade or signed original; the identity match remains probable.",
        "Box 195: verify signed full name, service branch, first appointment and the New York law firm's identity; corroborate the school years against institutional registers.",("army",),[
        result(None,None,"Attorney practicing in New York (probable identity match)","employment","medium",C,
               "Reported after law school and before OSS; exact firm, dates and any intervening duty unknown","documented_prewar",
               "Şahin Yedek’s biographical account places Russell Higginson Dorr in New York legal practice before OSS.",
               "The account dates the change only after Pearl Harbor, not to December 1941 itself. No firm or first OSS order is named, and the later banking career and any work by another Dorr are not earlier employment.",
               ("yedek",),("index","frus"),field="unnamed",location=("New York","New York","United States")),
        result("harvard","Harvard Koleji","Undergraduate student; 1935 graduation reported","student","medium",C,
               "Graduation year reported in a scholarly biographical account","documented_prewar",
               "Yedek reports that Russell Higginson Dorr graduated from Harvard College in 1935.",
               "The reported class year precedes OSS, but a school register has not been inspected. No Harvard employment is established.",
               ("yedek",),("index","frus"),end="1935",location=("Cambridge","Massachusetts","United States")),
        result("columbia","Columbia Hukuk Fakültesi","Law student; 1938 graduation reported","student","medium",C,
               "Graduation year reported in a scholarly biographical account","documented_prewar",
               "Yedek reports that Russell Higginson Dorr graduated from Columbia Law School in 1938.",
               "The reported education predates OSS. The institutional register and degree type have not been independently verified.",
               ("yedek",),("index","frus"),end="1938",location=("New York","New York","United States")),
    ])
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,page=122,
                      reviewer="Before OSS: printed page 122, pinned Army and dated institutional review")
    for doc in bundle["sources"]:
        doc["access_date"] = "2026-12-01"
    for update,attempt in zip(bundle["person_updates"],bundle["research_attempts"],strict=True):
        row = int(attempt["key"].rsplit("-",1)[1])
        if row in HOLDS:
            attempt.update(query_text=f"p. 122/{row}, {HOLDS[row][0]}: {HOLDS[row][3]}",
                           rejection_reasons=HOLDS[row][4],query_variant_type="archival_and_identity_followup")
            update["archival_review_priority"] = "high" if HOLDS[row][2]==I else "medium"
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
