"""Save the remaining page 264 source-specific archival and identity referrals."""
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
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1174-p264-close-"
OUT = ROOT / "research/evidence-page264-closeout_batch-1174_2026-11-30.json"
I, R = "needs_identity_review", "requires_archival_review"

# Exact printed name, box, total literal given/family hits and middle-agreement
# hits, disposition, search actually performed, reason withheld, next action, sources.
REVIEWS = {
    1: ("Peter C Lamas",428,(0,0),R,"Peter C. Lamas, Peter Lamas, 1930s–40s work and wartime personnel",
        "No literal Army hit. General wartime Lamas and similarly spelled results do not independently support the forename, middle initial or an earlier occupation.",
        "Verify full C., age or locality and signed workplace before accepting a search variant.",()),
    2: ("Eugene M Lamb",429,(14,1),I,"Eugene M. Lamb, Eugene Lamb, wartime work and directories",
        "One of fourteen literal Army names agrees on M. The unnumbered row has no independent bridge to it. Later same-name listings and differently initialized candidates do not substantiate a pre-OSS employer.",
        "Compare original biographical and earlier job statements, then seek dated contemporary employee or service records.",()),
    3: ("Floyd E Lamb",429,(13,2),I,"Floyd E. Lamb and Floyd Lamb; early work, records and Nevada rancher exclusion",
        "Two of thirteen literal Army names match E. A Nevada legislative memorial expressly names the rancher Floyd R. Lamb, not E.; his ranch and later public career are not assigned. No corroborated period employer was found for E.",
        "Obtain full E., signed earlier career and wartime locality before repeating the directory search.",("floyd-r",)),
    4: ("Sherman D Lamb",429,(4,1),I,"Sherman D. Lamb and Sherman Lamb; newspaper and early Army or work search",
        "Only one of four literal Army names has D. The unnumbered index record has no corroborating service or employment field. Uninitialized wartime results cannot fix that identity.",
        "Verify written middle name and branch or civilian appointment before attaching dates.",()),
    9: ("Gerard N Lambert",429,(6,0),I,"Gerard/Gérard N. Lambert and Captain Lambert; officer rolls and prewar roles",
        "All six literal Army candidates have different middle information. Bare-name results for French and U.S. figures do not independently match the exact initialized captain or establish an earlier post.",
        "Check commission branch, exact full N., any alternate name and dated prior posting.",()),
    10: ("Lloyd W Lambert",429,(8,0),I,"Lloyd W. Lambert, Lambert/Lamb; USN lieutenants, Navy publications and work",
         "All eight literal Army candidates differ in middle portion. The six-digit Navy index field is not an ordinary Army match, and search results for Lloyd W. Lamb and other Lambert officers do not establish his commission or earlier history.",
         "Compare the protected field in a Navy officer register or signed commission; request earlier duty or civilian work.",()),
    11: ("Otis P Lambert",429,(7,1),I,"Otis P. Lambert; regional and Army WWII records, exact field, work and obituary",
         "The exact Army field did not return a match. One of seven same given/family names agrees on P. Published wartime histories reviewed did not attach a prior job to the indexed person.",
         "Verify printed field and full P., then compare Army unit and original employment declaration.",()),
    12: ("Rene Lambert",429,(6,0),I,"Rene/René Lambert, French wartime files, resistance aliases and earlier work",
         "The same spelling appears in separate French wartime contexts: as an alias of Robert Lefranc and in an SAS roster. The unnumbered OSS row cannot choose between either or six bare-name Army hits. The contexts do not prove a pre-OSS assignment for this filing.",
         "Inspect the two wartime leads only after Box 429 establishes a full identity, signed alias, branch or dated assignment.",("rene-1943","rene-1944")),
    14: ("Robert Lambert",429,(129,0),I,"Robert Lambert, Major Lambert; 1940s officer, OSS and civil occupational records",
         "There are 129 literal Army given/family hits without middle information on the NARA row. The six-digit protected field was not equated to an ordinary Army field. Uninitialized wartime references could not supply two independent identifiers or a pre-OSS employer.",
         "Find branch, full name, original commission and two corroborating identifiers before assigning a same-name military or civilian career.",()),
    15: ("Ross W Lambert",429,(6,2),I,"Ross W. Lambert, Ross Lambert; Army personnel, memorials and earlier work",
         "The exact Army field returned no match; two of six literal Army candidates carry W. No reviewed source independently links either to the distinctive technician-grade row or dates work.",
         "Check original grade and protected field, signed full W. and date of civilian declaration.",()),
    17: ("Elizabeth L Lambie",429,(0,0),R,"Elizabeth L. Lambie, Elizabeth Lambie and E. L. Lambie; civil work and historical directories",
         "No literal Army hit. A later obituary or family listing under an uninitialized or married form cannot identify the P-3 applicant or substantiate earlier work.",
         "Obtain the employment application, full given names and documented variants before tracing earlier institutions.",()),
    18: ("Maria M Lambrecht",429,(0,0),R,"Maria M. Lambrecht, Marie Lambrecht, wartime civil service and employer",
         "No literal Army hit. Alternate given names and other Lambrecht servicemembers are not a documentary bridge to this CAF-5 filing. No earlier job is independently documented.",
         "Confirm whether Maria or Marie was used in original personnel papers; establish full middle name and earlier employer.",()),
    19: ("Cora M Lambright",429,(0,0),R,"Cora M. Lambright, Cora Lambright, contemporary employers and additional-name candidates",
         "No literal Army hit; similarly named burial references and the separate civilian Lambright entry do not corroborate this woman’s identity or a previous workplace.",
         "Check full M., original CAF-5 appointment, and any earlier or married name before assigning directory records.",()),
    20: ("Hazel L Lambright",429,(0,0),R,"Hazel L. Lambright, Hazel Lambright; civil-service and prewar work",
         "A county cemetery schedule repeats the initialized name, but it does not establish a relationship to the civilian OSS filing or earlier employment. No literal Army hit. The separate Cora filing is not evidence for Hazel.",
         "Obtain the signed CAF-2 appointment, locality and prior work; compare the cemetery name only after independent identification.",("hazel",)),
    21: ("Mary L Lamme",429,(0,0),I,"Mary L. Lamme, Mary Louise Lamme; naval officers and institutional finding aids",
         "The Library of Congress lists undated Mary Louise Lamme correspondence in the Standley papers. The finding aid does not verify initial expansion for this lieutenant, prior occupation, work dates, or a relationship to the admiral beyond correspondence.",
         "Inspect the letter and match the original Navy commission before claiming any office or job.",("lamme-loc",)),
    25: ("Martha H Lampson",429,(0,0),I,"Martha H. Lampson, Martha Lampson, wartime Army/civilian and Rochester employment lead",
         "A veterans cemetery transcription identifies a namesake but no prior work. The tempting Rochester purchasing-agent result occurs under a different directory group: the word Lampson is in a different entry. The box company's job is not adopted.",
         "Verify full name and any earlier surname from the original CAF-9 file, then establish dated civilian work or chronology of any military service.",("martha-va","martha-directory")),
    26: ("Ida P Lampton",429,(1,0),I,"Ida P. Lampton and Ida Lampton; WAAC and 1940 census index",
         "The printed A-prefixed field is longer than the supported WAAC format. The only literal ordinary Army name differs in middle information. An uninitialized Allen County census lookup is a locator, not a linked occupation.",
         "Check the signed number class and expanded P., then retrieve the actual schedule only if corroborated.",("ida-census",)),
    27: ("William C Lamson",429,(5,1),I,"William C. Lamson, William Lamson, variants, institutional and wartime records",
         "Only one of five literal Army candidates carries C. The Dartmouth wartime roster attributes the plant-protection job to Samuel A. Lamson, not William. None of the searched sources bridges this unnumbered name to that work.",
         "Obtain the signed full C. and earlier assignment; compare the proper Lamson in the appropriate region.",("lamson-dartmouth",)),
    28: ("Frederic Lamuche",429,(0,0),I,"Frédéric/Frederic Lamuche or Lamuché; French resistance and military registers",
         "A discovery index to a 1908 Gironde military register lists Frédéric Charles Marie Bertrand Lamuche, but the unnumbered index does not establish those additional names or country. Neither a link to OSS nor the underlying role was verified.",
         "Retrieve the French original only after the OSS file supplies full names, birth period or earlier locality; do not import a namesake military or civilian career.",("lamuche-gironde",)),
    30: ("Edmund Lancaster",430,(1,0),I,"Edmund Lancaster and E. Lancaster; British and U.S. officer and employment records",
         "One literal bare Army name lacked corroborating evidence from the unnumbered row. Wartime results involving the aircraft or other individuals named Lancaster do not identify this person.",
         "Review original appointment, middle name and branch or civilian locality before adopting any duty.",()),
    31: ("Roy Lancaster",430,(13,0),I,"Roy Lancaster; wartime U.S. service and regional newspaper/archival records",
         "The exact field returned no match and thirteen literal names provide alternatives. The Humboldt history's Roy Lancaster was drafted in 1951 and is not verified for this PFC's WWII record. Other initialized or Allied names do not supply a bridge.",
         "Verify original Army number and date of first posting, including the full name, before assigning an earlier occupation.",("roy-humboldt",)),
    32: ("Stephen E. Lancaster",430,(1,0),I,"Stephen E. Lancaster, Stephen Lancaster and S. E. Lancaster; military and prior work",
         "The single literal Army candidate disagrees on the middle field. Nothing independently ties the unnumbered index entry to a contemporary employer or wartime position.",
         "Recover full E. and signed earlier work or assignment; retain the printed punctuation.",()),
    34: ("Kathryn D Lander",430,(0,0),R,"Kathryn D. Lander, Katherine Lander and K. D. Lander; civil appointment and work",
         "The literal Army search is negative. Recent names and differently initialized civil records do not identify the twentieth-century appointment or prior job.",
         "Read the original civilian appointment, signed name and work history; check geographical and documented-name variants only then.",()),
    37: ("Anthony Landi",430,(8,0),I,"Anthony Landi, Antonio Landi; wartime personnel, press and civilian work",
         "Eight literal Army names, an initialized naval casualty and a separately named junior in a 1946 newspaper give alternatives. The unnumbered row does not establish branch or suffix. Neither the naval service nor newspaper work is transferred.",
         "Compare branch, full name, suffix and wartime addresses in the archival record without publishing personal addresses; seek dated earlier work.",("landi-1946",)),
    39: ("Louis H Landorf",430,(0,0),R,"Louis H. Landorf, Louis Landorf; Naperville archives and dated directories",
         "DuPage County's tax ledger names Louis H. Landorf in 1947 but does not establish work or an independently linked OSS identity. The literal Army corpus contains no matching name.",
         "Check original civilian appointment, full H. and prewar locality. Do not construe postwar land ownership as occupation or employer.",("landorf-tax",)),
    41: ("Jesse F Landrum",430,(3,1),I,"Jesse F. Landrum and Jesse Landrum; Army captain and historical local records",
         "The shortened Army comparison did not identify a record; one of three literal Army candidates carries F. A 1961 newspaper identifies a civic election, not war service or prior employment. A nearby law chronology in another publication is not his.",
         "Match the captain’s exact commission, signed full F., location and dated earlier assignment before attaching any civilian role.",("landrum-1961",)),
}


def build(db,comparison,census,waac,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,264):
        raise ValueError("Use the pinned page 264 comparison and literal name census.")
    matches={e["row"]:e for e in comparison["rows"] if e["page"]==264}
    for r in (11,15,31,41):
        row=matches[r]
        basis="seven_digit_zero_padded_lead" if r==41 else "exact_eight_digit"
        if (row["comparison_basis"],row["shared_identifier"],row["matches"])!=(basis,False,[]):
            raise ValueError(f"Recheck negative bounded comparison 264/{r}.")
    prefix_shape=db.execute("""
        SELECT length(serial_number_normalized),substr(serial_number_normalized,1,1)
        FROM source_records WHERE source_page=264 AND source_row_number=26
    """).fetchone()
    if prefix_shape!=(8,"A") or waac["waac_printed_prefix_fields_considered"]!=1:
        raise ValueError("Recheck the unsupported longer printed prefix at 264/26.")
    outstanding=db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=264 AND p.research_status='not_started'
    """).fetchall()
    if {r for (r,) in outstanding}!=REVIEWS.keys():
        raise ValueError("Recheck the page 264 unreviewed cohort.")
    idx,army,*_=official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=264",
             archival_identifier="RG 226, Entry A1-224, Boxes 428–430",locator="Printed p. 264; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned literal-name and bounded field probes, compared separately"),
        source(P+"floyd-r","https://www.leg.state.nv.us/Division/Legal/Lawlibrary/Statutes/72nd/Stats2003R01.html",
               "Nevada Senate Concurrent Resolution 8, memorial to Floyd R. Lamb",None,"Nevada Legislature","2003",
               "Resolution No. 15, publication identifies different middle initial and separate ranching history",A),
        source(P+"rene-1943","https://www.cnd-castille.org/wp-content/uploads/2021/10/infiltrations_into_france.pdf#page=95",
               "History of WWII Infiltrations into France, Appendix 36","Pierre Tillet","CND-Castille","2021",
               "PDF image 95, René Lambert used for Robert Lefranc in the wartime compilation; identity not transferred",C),
        source(P+"rene-1944","https://www.cnd-castille.org/wp-content/uploads/2021/10/infiltrations_into_france.pdf#page=183",
               "History of WWII Infiltrations into France, Appendix 36","Pierre Tillet","CND-Castille","2021",
               "PDF image 183, August 18, 1944 SAS roster, lieutenant René Lambert; same compilation, separate dated context",C),
        source(P+"hazel","https://co.jefferson.tx.us/historical_commission/files/Cemeteries/Jefferson_County_Cemeteries_Vol_1.pdf#page=87",
               "Jefferson County Cemeteries, Volume 1",None,"Jefferson County Historical Commission",None,
               "PDF image 87, initialized namesake; no employment or wartime identity",B),
        dict(source(P+"lamme-loc","https://tile.loc.gov/storage-services/service/gdc/gdcfindingaidpdfs/ms009310/ms009310.pdf#page=8",
                    "William Harrison Standley Papers: finding aid",None,"Library of Congress, Manuscript Division",None,
                    "PDF image 8, general correspondence entry Mary Louise Lamme, undated",A),
             archival_identifier="Manuscript Division, MSS41178; Standley Papers"),
        source(P+"martha-va","https://www.interment.net/united-states/arizona/maricopa-county/phoenix/national-memorial-cemetery-of-arizona/transcription/58.php?page=503&sort=za",
               "National Memorial Cemetery of Arizona burial transcription",None,"Interment.net / Department of Veterans Affairs data",None,
               "Martha H. Lampson namesake; entry does not supply a pre-OSS occupation or independently link to this filing",C),
        source(P+"martha-directory","https://www.libraryweb.org/rochcitydir/images/1936/1936m.pdf#page=19",
               "Rochester city directory, 1936",None,"Central Library of Rochester and Monroe County","1936",
               "PDF image 19, M surname section; purchasing-agent line is not under Lampson",C),
        source(P+"ida-census","https://www.acgsi.org/census40/la.asp",
               "1940 Population Schedule of Allen County: name index",None,"Allen County Genealogical Society of Indiana","1940",
               "Fort Wayne Ward 11; enumeration district 94-114, sheet 6A; Ida Lampton without a middle initial",C),
        source(P+"lamson-dartmouth","https://archive.dartmouthalumnimagazine.com/article/1943/2/1/government-war-work",
               "Government War Work",None,"Dartmouth Alumni Magazine","1943-02",
               "January 1943 survey summarized in the February issue; line naming Samuel A. Lamson, not William C.",B),
        dict(source(P+"lamuche-gironde","https://www.geneanet.org/registres/view/2215353/118",
                    "Gironde military muster roll: name-index discovery",None,"Archives départementales de la Gironde register, Geneanet lookup",
                    "1908","Call number 1 R 1395, full name of a possible candidate; no identity or career adopted",C),
             archival_identifier="AD Gironde 1 R 1395"),
        source(P+"roy-humboldt","https://martha-roscoe.squarespace.com/s/JRS-Humboldt-County-Heroes.pdf#page=8",
               "Humboldt County Heroes",None,"Humboldt Historian / local history reprint","2000",
               "Roy Lancaster career narrative, mentions draft in 1951; later namesake not treated as the indexed PFC",C),
        source(P+"landi-1946","https://www.digifind-it.com/summit/DATA/newspapers/herald/1946/1946-09-19.pdf#page=14",
               "The Summit Herald, September 19, 1946",None,"The Summit Herald / Summit newspaper archive","1946-09-19",
               "PDF image 14, announcement uses Anthony Landi Jr.; context only",C),
        dict(source(P+"landorf-tax","https://collectorbooks.dupageco.org/CollectorBooks/1900/1947/1947_DuPage%20Lot%20Book_Naperville_79.pdf#page=54",
                    "Naperville taxable lots, assessor's book 79",None,"DuPage County","1947",
                    "PDF image 54, initialized namesake; postwar property listing, not occupation",A),
             archival_identifier="DuPage County collector book 79, Naperville"),
        source(P+"landrum-1961","https://newspapers.swco.ttu.edu/server/api/core/bitstreams/3ef32be7-d024-46e0-9bee-57f3ab877216/content#page=1",
               "It's Clean-Up, Paint-Up, Fix-Up Time",None,"Texas Tech University Southwest Collection newspapers","1961-04-06",
               "Front page local election brief names Jesse F. Landrum; no corroborated wartime or prior work",C),
    ]
    cases={}
    for r,(name,box,expected,status,_,reason,action,refs) in REVIEWS.items():
        counts=census["counts_by_printed_row"][str(r)]
        if (sum(counts.values()),counts.get("middle_agrees",0))!=expected:
            raise ValueError(f"Recheck the literal census for 264/{r}.")
        cases[r]=(name,box,"not_started",0,"ambiguous" if status==I else "unresolved",status,None,
                  reason,f"Box {box}: {action}",("army",*refs),[])
    b=assemble(db,started,completed,docs,[],cases,prefix=P,page=264,
               reviewer="Before OSS: row-specific documentary discovery, rejection and archival referrals")
    by_key={d["key"][len(P):]:d["stable_url"] for d in docs}
    for att in b["research_attempts"]:
        r=int(att["key"].rsplit("-",1)[1])
        _,_,_,_,queries,why,_,refs=REVIEWS[r]
        att.update(query_text=f"Printed page 264/{r}: {queries}. Official OSS index, bounded Army census and targeted exact/variant source discovery.",
                   query_variant_type="archival_research_and_disambiguation",rejection_reasons=why)
        if refs:
            att["research_notes"]+=" Reviewed context: "+"; ".join(by_key[k] for k in refs)+"."
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census","waac-scan"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.waac_scan.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
