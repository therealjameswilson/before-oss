"""Record the remaining first reviews of the page 256 cohort."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1166-p256-close-"
OUT = ROOT / "research/evidence-page256-closeout_batch-1166_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"
# Literal Army name census validates the reviewed candidates; it does not identify them.
CASES = {
    1: ("Tatsu Kondo",0,0,I,"Tatsu Kondo and exact wartime Manzanar press and official records",
        "The War Relocation Authority minutes name a Tatsu Kondo as a PTA historian on October 29, 1942. A contemporary Manzanar publication also names Tatsu Kondo in a Red Cross setting. Neither establishes paid work or links the unnumbered OSS filing to that person.",
        "Compare the signed name and wartime locality with Manzanar records; do not infer a relationship to Choyei Kondo or an employer from the PTA minutes."),
    4: ("Stanley Konieczko",0,3,R,"Stanley Konieczko, Stanisław Konieczko and Polish wartime military records",
        "The Polish Institute of National Remembrance publication names a Lieutenant Stanley Konieczko in OSS. The shorter field did not match the padded comparison, and three Army name candidates cannot be separated by the index's absent middle data. The publication concerns OSS service, not an earlier job.",
        "Verify the full name, commissioned appointment and previous unit or dated civilian history before assigning a pre-OSS posting."),
    6: ("Jack Konigsberg",0,0,R,"Jack Konigsberg, Königsberg and Jacob as a search variant; period OSS and press records",
        "No literal Army name hit or written link confirms an expanded first name. Same-surname articles and later professionals cannot establish the identity or first wartime assignment.",
        "Check signature, aliases only if documented, dates, and actual earlier workplace or schooling."),
    7: ("Hendrick Konijn",0,0,R,"Hendrick Konijn, Hendrik Konijn and Dutch wartime indexes",
        "The literal Army census returned no name. Dutch surname leads and the different spelling of Henry J. Koning do not establish the same person or any pre-OSS work.",
        "Get signed original spelling, earlier locality and wartime chronology; do not equate Konijn and Koning."),
    9: ("Henry J Koning",0,1,I,"Henry J. Koning, Henry Koning and variant surnames; Army field and WWII occupation",
        "No exact Army field hit. The one literal first and last name lacks the J. printed in the index, and Dutch-language variants are not evidence that the records agree.",
        "Compare the field type and full middle name on the signed papers; obtain employer or earlier service orders."),
    13: ("M G Konos",0,0,R,"M. G. Konos, unpunctuated initials, and separately spelled Kontos",
        "The index supplies initials rather than an expanded first name. Neither the Army name census nor variant-surname hits support a name expansion or a merger with the adjacent William G. Konos.",
        "Recover signed given names and any documented Greek-script form; locate signed prewar work history."),
    14: ("William G Konos",0,0,I,"William G. Konos, William Konos, and separately spelled Kontos",
        "No literal Army name hit. A 2010 London electoral entry has the same initialized name, but it provides no wartime chronology or OSS link. The separate Konos and Kontos filings remain separate.",
        "Check full signed name, birth-era locality and earliest employment evidence before testing the variant spellings."),
    17: ("Harry G Kontos",1,1,I,"Harry G. Kontos; literal Army census and later veterans records",
        "One Army candidate agrees on the initialized name but no printed field or other source ties the unnumbered OSS filing to that card. A later veterans record supports Army service for a namesake and not a dated earlier workplace.",
        "Compare signed full name, earlier locality and dates with the matched literal card. Obtain the civilian history privately."),
    21: ("Robert L Koop",2,3,I,"Robert L. Koop, Robert Koop, and military or prewar job search",
        "No padded comparison for the short index field returned an Army record. Two literal names agree on L. and a third differs; surname and first name by themselves cannot select one.",
        "Verify field type, full L., and registered locality or military branch before accepting any earlier occupation."),
    24: ("Kay Kopcha",0,0,R,"Kay Kopcha, period workplace or wartime office, and Kay as a possible nickname",
        "No literal Army hit or dated workplace independently identifies the unnumbered entry. Later names in press and cemetery indexes do not establish that Kay is an alias for any specific given name.",
        "Recover the original signed full name and earlier role or schooling, without guessing a given name."),
    27: ("Michael Kopenits",0,1,I,"Michael Kopenits, wartime service, period press and occupation",
        "One literal Army name is an uncorroborated candidate; the shorter printed field produced no padded comparison. Later namesake results do not place that individual in this OSS file or in pre-service work.",
        "Identify the field type and signed middle data; verify prior occupation from the signed application rather than a similar obituary."),
    29: ("Stanley Koplan",0,1,I,"Stanley Koplan and Koplon as a search variant; military records and period employment",
        "No exact Army field result. The one Army first-and-last-name candidate has no comparable middle entry in the index; alternate spellings introduce extra candidates without confirming dated work.",
        "Compare field type, signed full name and early locality; verify the workplace before publishing."),
    30: ("Edwin F Koplin",1,1,I,"Edwin F. Koplin, Edwin Koplin, period directories and Army records",
        "One Army name agrees on F., but the original file is unnumbered and lacks an independently matched locality or assignment. Similar occupation hits cannot establish the employer.",
        "Compare signed full name and earlier locality against the Army candidate and a dated employer record."),
    34: ("Charles A Koppe",0,1,I,"Charles A. Koppe, Charles Koppe and Köppe; wartime records and prewar directories",
        "The one literal Army first-and-last-name record has a different middle initial. This is not a match to A., and the separate Charles Kopp entries are not aliases by name alone.",
        "Establish full A. and earlier locality or appointment directly from the file, then seek a dated job."),
    39: ("William F Korbel",0,1,I,"William F. Korbel, William Korbel and possible Central European surname variants",
        "No exact Army field hit. The only literal Army first-and-last name has different middle data. Later namesakes and school references cannot substitute for the indexed F. or establish paid work.",
        "Verify full F., field type and earlier locality before accepting a dated employment or school record."),
    44: ("Kate Korfer",0,0,I,"Kate Korfer, Kate Anneliese Korfer and Käthe Körfer; scholarly aid and archived correspondence",
        "The NYPL finding aid has a 1940 file for Kate Anneliese Korfer among non-grantees. The full name and dossier are useful leads; the finding aid does not prove this is the OSS person, name a workplace, or show employment by the committee.",
        "Compare the signed OSS dossier to NYPL manuscript collection 922, Box 82, Folder 22, for name, chronology and any separate earlier job."),
    45: ("Otto H Korican",0,0,R,"Otto H. Korican and O. H. Korican; wartime tribunal records and documented economist roles",
        "Harvard's trial archive and Cornell's Donovan collection place the initialized name with the U.S. chief counsel at Nuremberg in 1945; a 1960 government study confirms later economic work. Neither is a pre-OSS appointment. The short printed field is outside the strict comparison.",
        "Get the earliest signed appointment and pre-service occupation. Inspect wartime agency dates before treating the trials role as preceding or following any specific OSS posting."),
}
EXTRAS = {1:("wra",),4:("ipn",),14:("london",),44:("korfer",),45:("harvard","cornell","chile")}


def build(db, comparison, census, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin = ARMY_BULK_SHA256, ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,256):
        raise ValueError("Use the pinned page 256 comparison.")
    fields = {v["row"]:v for v in comparison["rows"] if v["page"]==256}
    for r,wanted in {4:"seven_digit_zero_padded_lead",9:"exact_eight_digit",21:"seven_digit_zero_padded_lead",
                     27:"seven_digit_zero_padded_lead",29:"exact_eight_digit",39:"exact_eight_digit"}.items():
        if fields[r]["comparison_basis"]!=wanted or fields[r]["matches"]:
            raise ValueError(f"Recheck the negative Army comparison for row 256/{r}.")
    rows = db.execute("""
        SELECT s.source_row_number,p.person_id,p.display_name,s.box_number,p.research_attempt_number
        FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=256 AND p.research_status='not_started' ORDER BY 1
    """).fetchall()
    if {r[0] for r in rows}!=CASES.keys():
        raise ValueError("Recheck the remaining page 256 cohort.")
    idx,army,*_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=256",
             archival_identifier="RG 226, Entry A1-224, Boxes 416–417",locator="Original printed index p. 256"),
        dict(army,key=P+"army",locator="Pinned literal name census and exact/padded comparisons; not an employer source"),
        source(P+"wra","https://digicoll.lib.berkeley.edu/record/174330/files/cubanc_35_1_00261512ta.pdf#page=10",
               "Minutes of the First Manzanar P.T.A. meeting","War Relocation Authority","Bancroft Library, UC Berkeley","1942-10-29",
               "PDF image 10; PTA election, exact same-name lead only",B),
        source(P+"ipn","https://przystanekhistoria.pl/download/166/75499/Biuletyn8-92011popr.pdf#page=105",
               "Biuletyn Instytutu Pamięci Narodowej, August–September 2011",None,"Institute of National Remembrance (Poland)","2011",
               "PDF image 105, Lieutenant Stanley Konieczko and OSS service, not preceding work",C),
        source(P+"london","https://data.london.gov.uk/download/e64qp/5fa51a32-5e23-4929-b3bd-2d572240a006/London-Borough-Council-Elections-2010.pdf#page=169",
               "London Borough Council Elections 2010",None,"Greater London Authority","2010",
               "PDF image 169, same initialized name in a non-contemporary record",B),
        source(P+"korfer","https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf#page=77",
               "Guide to the Emergency Committee in Aid of Displaced Foreign Scholars records",None,"New York Public Library",None,
               "PDF image 77, Box 82, Folder 22, Series I.B Non Grantees",B),
        source(P+"harvard","https://nuremberg.law.harvard.edu/documents/451884-trial-brief-against-hermann?mode=image",
               "Trial brief against Hermann Goering",None,"Harvard Law School Library Nuremberg Trials Project","1945",
               "Associated people, Otto H. Korican, US war crimes staff",B),
        source(P+"cornell","https://digital.library.cornell.edu/catalog/nur00682",
               "Preliminary Brief on ‘The Economic Case’","O. H. Korican","Cornell Law Library, Donovan Nuremberg Trials Collection",None,
               "Creator and heading, Office of U.S. Chief of Counsel, item nur00682",B),
        source(P+"chile","https://obtienearchivo.bcn.cl/obtienearchivo?id=documentos%2F10221.1%2F99547%2F1%2F283310.pdf&origen=BDigital#page=2",
               "The Effects of Inflation Upon the Rate and the Productivity of Chilean Investment, 1949 to 1958","Otto H. Korican",
               "U.S. Operations Mission to Chile; Biblioteca del Congreso Nacional de Chile","1960",
               "PDF image 2, author, later role only",B),
    ]
    updates,attempts = [],[]
    for r,pid,name,box,prior in rows:
        expected,agree,total,status,query,why,follow = CASES[r]
        counts = census["counts_by_printed_row"][str(r)]
        if (name,counts.get("middle_agrees",0),sum(counts.values()),prior,box)!=(
            expected,agree,total,0,416 if r<=32 else 417
        ):
            raise ValueError(f"Recheck the original row and private name comparison at 256/{r}.")
        extras = [d["stable_url"] for d in docs if d["key"] in {P+k for k in EXTRAS.get(r,())}]
        action = f"Box {box}: {follow}"
        updates.append(dict(person_id=pid,identity_status="ambiguous" if status==I else "unresolved",
            identity_evidence=why,research_status=status,manual_review_required=True,
            archival_review_priority="high" if status==I else "medium",next_action=action))
        attempts.append(dict(key=P+f"attempt-{r}",person_id=pid,source_adapter="manual_primary_source_review",
            attempt_number=1,started_at=started,completed_at=completed,
            query_text=f"Printed 256/{r}, Box {box}; index, pinned Army census; discovery: {query}.",
            query_variant_type="archival_research_and_disambiguation",outcome="source_reviewed",
            sources_reviewed=2+len(extras),research_notes=why+(" Reviewed: "+"; ".join(extras)+"." if extras else ""),
            rejection_reasons=why,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS: page 256 identity and archival referrals",
                sources=[dict(d,access_date=DATE) for d in docs],person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("database","comparison","name-census"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--started",required=True)
    p.add_argument("--completed",required=True)
    a=p.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(a.comparison.read_text()),json.loads(a.name_census.read_text()),a.started,a.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
