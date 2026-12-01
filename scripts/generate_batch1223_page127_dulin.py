"""Record Dulin's documented Cairo transition and distinct page 127 source reviews."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1220_page126_closeout import ARMY_BULK_SHA256, ARMY_BULK_RECORDS
from scripts.list_source_inspection_gaps import select_gaps

P = "b1223-p127-dulin-"
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page127-dulin_batch-1223_2026-12-01.json"
REVIEWER = "Before OSS: page 127 documentary reviews and checked Army comparisons"
I, R = "needs_identity_review", "requires_archival_review"

# Published-row name census: total, matching middle marker, missing middle marker.
CENSUS = {3:(0,0,0),6:(0,0,0),7:(0,0,0),8:None,9:(1,0,0),11:(0,0,0),12:(0,0,0),
          13:(4,1,0),14:(10,0,0),16:(0,0,0),28:(1,1,0),35:(0,0,0),38:(2,0,0),42:(0,0,0)}

# Indexed name, box, prior attempt number, identity state, queries/inspection,
# interpretation, proposed next action, inspected context outside the index/Army files.
HOLDS = {
    6: ("Theodore R Dulong",203,1,"ambiguous","Theodore R. Dulong/Dulion; Arlington burial index; Army literal and variant-name discovery",
        "The pinned Army file yields no literal Theodore Dulong. The Arlington transcription has an Army private Theodore R. Dulion, but the spelling differs and neither the index nor the burial entry gives an independent first-posting or locality match.",
        "Confirm the original handwritten surname and full middle name. Compare the burial and first service record only if an independent service detail agrees.",("dulion",)),
    7: ("Larry J Dumas",203,1,"unresolved","Larry J./Larry Dumas; wartime press and service discovery; exact protected-field and literal Army checks",
        "The pinned file returns neither an exact protected-field hit nor the literal name. Differently named Dumas soldiers are not evidence for the indexed Larry J.; neither an earlier employer nor the branch is established.",
        "Establish the signed full middle name, branch and first appointment. Compare local press or draft registration after the dossier supplies an independently corroborated locality.",()),
    8: ("H Dumesnil-Rev",203,13,"unresolved","Dumesnil-Rev, H. Dumesnil, Dumesnil abbé/père, French and Canadian clerical directories and archival discovery",
        "Visual inspection confirms Dumesnil-Rev and H. in separate fields. Do not turn Rev into an assigned clerical title. The institutional pamphlet and Jesuit necrology hits concern differently named or historically incompatible persons.",
        "Request the original signed name and determine the meaning of Rev in the dossier before looking for a parish or another employing institution. Do not infer nationality or an order.",("mcmaster","jesuit")),
    9: ("Earl Dumm",203,1,"ambiguous","Earl Dumm, 1941 and 1942 Klamath Falls newspaper images and Army literal name census",
        "Klamath Falls reporting names Earl Dumm in the city in 1941 and documents a namesake working for Klamath Moulding Company in September 1942. One Army entry gives the literal name, but no independent record links the Oregon locality or mill employment to this filing.",
        "Compare signed full name and earliest posting with the 1942 Klamath Falls work record. Keep the employer as a lead until identity is independently established.",("earl-work","earl-1941")),
    11: ("Eugene C Dumond",204,1,"unresolved","Eugene C. Dumond/Du Mond/Dumont; wartime municipal honor and Army roster discovery",
        "No literal Army name. The municipal veterans roster names a different Dumond; the air group roster names Lloyd T. Dumond. Neither corroborates the filing or identifies Eugene C.'s employer.",
        "Get the full signed C., original spelling and an independently dated posting or locality. Keep the neighboring Eugene L. Dumont original separate.",("andover","air-roster")),
    12: ("Betty Dumont",204,1,"unresolved","Betty/Elizabeth Dumont; WWII exact, alias, civilian and archival discovery; Army literal census",
        "No literal Army name. The university magazine's Dumont and Betty names appear in different entries. No signed source supplies Elizabeth as an expansion or establishes a pre-OSS workplace.",
        "Check the signed given and middle names, any documented alternate surname, first appointment and locally dated work or education.",("uml",)),
    13: ("Eugene L Dumont",204,1,"ambiguous","Eugene L. Dumont/Du Mont and wartime alumni roster; literal and comparison-only Army checks",
        "One of four literal Army entries gives L., but the comparison-only leading zero yields no match. The Dartmouth wartime directory's Dumont has different given and middle names; it does not support a branch or workplace for Eugene L.",
        "Check the original field type and signed full L., then verify first posting and a civilian source from a corroborated locality.",("dartmouth",)),
    14: ("George Dumont",204,1,"ambiguous","George/Georges Dumont; wartime official historical report and Army name census",
        "Ten literal Army records provide no independent discriminator. NARA's OSS declassification report refers to a Dumont in the German Foreign Office without a given name. Do not transfer that role or assume it belongs to George.",
        "Identify full signed name, first appointment and dated locality before comparing Army names or pursuing the German Foreign Office namesake.",("iwg",)),
    16: ("Ruth Dunahoo",204,1,"unresolved","Ruth Dunahoo/Dunahoo Ruth, wartime newspaper, employment and state records; Army literal census",
        "No literal Army name. The Georgia audit uses the surname on a different initialized line; nearby press names and surname variants do not establish the indexed Ruth's locality or work.",
        "Look for a signed middle name, first duty and a dated locality before comparing a personnel directory or employer register.",("georgia",)),
    28: ("Reid B Duncan",204,1,"ambiguous","Reid B. Duncan; officer and scientific appointment discovery; Cornell alumni obituary; Army literal and comparison-only checks",
        "Cornell records a Reid B. Duncan with a 1938 doctorate. The Army name census has one initialized record but the comparison-only leading zero returns no file. Neither independently connects the doctoral recipient to the indexed lieutenant or establishes paid employment.",
        "Compare signed full middle name, branch, first commission and academic history in box 204. Cornell attendance does not imply university employment.",("cornell",)),
    42: ("Doris J Dunich",205,1,"unresolved","Doris J./Doris Dunich, wartime and occupational discovery; Maryland alphabetical index; Army literal census",
        "The Maryland reference is a later name index, not a wartime work or service record. No literal Army candidate or second usable matching detail ties it to the OSS filing.",
        "Verify signed full J., first appointment and prewar locality. Use a period directory or employer source only after those identifiers are independently corroborated.",("maryland",)),
}


def build(db, comparison, census, started, completed):
    pin = (ARMY_BULK_SHA256, ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"], comparison["source_records_scanned"]) != pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    ) != (*pin, 127) or datetime.fromisoformat(started) > datetime.fromisoformat(completed):
        raise ValueError("Use pinned canonical page 127 comparisons and ordered timestamps.")
    gaps = select_gaps(db, page=127, limit=50)
    if gaps["people_matching"] != 29 or not CENSUS.keys() <= {p["row_in_page"] for p in gaps["people"]}:
        raise ValueError("Recheck page 127 checkpoint.")
    checked = {r["row"]:(r["comparison_basis"],len(r["matches"])) for r in comparison["rows"]
               if r["page"]==127 and r["row"] in CENSUS}
    if checked != {7:("exact_eight_digit",0),13:("seven_digit_zero_padded_lead",0),
                   28:("seven_digit_zero_padded_lead",0)}:
        raise ValueError("Recheck every applicable protected field without changing printed values.")
    for row, expected in CENSUS.items():
        count = census["counts_by_printed_row"].get(str(row))
        found = None if count is None else (sum(count.values()), count.get("middle_agrees",0),count.get("middle_absent",0))
        if found != expected:
            raise ValueError(f"Recheck name census for 127/{row}.")
    idx, army, *_ = official()
    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=127",
             archival_identifier="RG 226, Entry A1-224, boxes 203–205",
             locator="Printed p. 127 and original name columns; protected fields withheld"),
        dict(army,key=P+"army",locator="Pinned Army full-name and protected-field comparisons for printed page 127"),
        dict(source(P+"warner","https://psywarorg.substack.com/p/oss-morale-operations-operational",
                    "The Story of Das Neue Deutschland","Eugene Warner, OSS European and Mediterranean Morale Operations",
                    "National Archives RG 226; PsyWar.Org transcription","1945-10-01",
                    "End of ‘Security Crisis’ section identifies Dulin's arrival from OWI Cairo in the first week of June 1944. Transcription published online; original orders not seen.",C),
             archival_identifier="NARA RG 226, Eugene Warner report of October 1, 1945"),
        source(P+"china-report","https://www.weihsien-paintings.org/NormanCliff/history/DOCUMENTS/NormanCliffDocuments%28WEB%29.pdf#page=63",
               "Chronological Report on Duck Mission","Office of Strategic Services, China Theater",
               "NARA reproduction in the Norman Cliff document collection","1945-09-07",
               "PDF image 63, report addressed to Roland Dulin as head of Morale Operations in China; identity, not Cairo payroll",A),
        dict(source(P+"waseda","https://prj-m20th.w.waseda.jp/yamamoto/profile/books/book02_05/content.htm",
                    "Black Propaganda: chapter 5 and source notes","Yamamoto Taketoshi","Waseda University",
                    None,"Notes 8 and 12–14 name Roland E. Dulin as author of separate reports in OSS China records",C),
             archival_identifier="Cites NARA RG 226, Entry 148, Box 1539, Folder 2008; Entry 154, Box 178, Folders 3068 and 3070"),
        dict(source(P+"payroll","https://www.govinfo.gov/content/pkg/SERIALSET-08558_00_00-010-0094-0000/pdf/SERIALSET-08558_00_00-010-0094-0000.pdf#page=8",
                    "Annual Report of the Alien Property Custodian for the Year 1925","United States Alien Property Custodian",
                    "Government Printing Office / GovInfo","1926",
                    "Printed p. 2 (PDF image 8), continuation of employee payroll, Roland E. Dulin in right column",A),
             archival_identifier="69th Congress, 1st session, Senate Document 94"),
        source(P+"senate","https://www.govinfo.gov/content/pkg/GPO-CRECB-1963-pt18/pdf/GPO-CRECB-1963-pt18-6-2.pdf#page=84",
               "Congressional Record, Senate","United States Congress","Government Printing Office / GovInfo","1963",
               "Printed p. 24089, diplomatic appointment for Roland E. Dulin of the District of Columbia; identity context only",A),
        source(P+"owi-guide","https://www.archives.gov/research/guide-fed-records/groups/208.html",
               "Records of the Office of War Information","National Archives and Records Administration","National Archives",None,
               "RG 208, sections 208.1 and 208.4; agency history and follow-up collection, not personal payroll evidence",A),
        source(P+"dulion","https://www.interment.net/united-states/virginia/arlington-national-cemetery/records.php?page=3233",
               "Arlington National Cemetery, combined transcription","Interment.net","Interment.net",None,
               "Alphabetical entry for Theodore R. Dulion; different spelling, no proven link to the OSS filing",C),
        source(P+"mcmaster","https://library.mcmaster.ca/finding-aid/pamphlets","Pamphlets Collection finding aid",None,
               "McMaster University Libraries",None,"Historical pamphlet entry under Abbé Dumesnil; does not identify H. or a wartime role",B),
        source(P+"jesuit","https://jesuitonlinenecrology.bc.edu/?f%5Btitle_facet%5D%5B%5D=priest&page=5&per_page=100&range%5Bbirth_year_iti%5D%5Bbegin%5D=1865&range%5Bbirth_year_iti%5D%5Bend%5D=1869&range%5Bvow_year_iti%5D%5Bbegin%5D=1900&range%5Bvow_year_iti%5D%5Bend%5D=1924&sort=name",
               "Jesuit Online Necrology","Boston College","Boston College",None,
               "Dionysius Dumesnil, different given name; no corroboration for the initial H. or the OSS filing",B),
        source(P+"earl-work","https://oregonnews.uoregon.edu/lccn/sn99063813/1942-09-09/ed-1/seq-7/",
               "Herald and News, September 9, 1942",None,"University of Oregon Libraries, Historic Oregon Newspapers","1942-09-09",
               "Printed p. 7, local briefs; the employment line for Earl Dumm at Klamath Moulding Company. Locality and workplace only.",C),
        source(P+"earl-1941","https://oregonnews.uoregon.edu/lccn/sn99063815/1941-05-06/ed-1/seq-5/",
               "The News and the Herald, May 6, 1941",None,"University of Oregon Libraries, Historic Oregon Newspapers","1941-05-06",
               "Printed p. 5, names Earl Dumm in Klamath Falls but does not report work or OSS service",C),
        source(P+"andover","https://lawpd.com/DocumentCenter/View/679/World-War-II-Veterans---D-PDF#page=17",
               "World War II Veterans: surnames beginning D",None,"Lawrence Police Department public document center",None,
               "Image 17 names Arthur A. Dumond, not Eugene C.",B),
        source(P+"air-roster","https://www.303rdbg.com/rost-cd.html","303rd Bomb Group personnel C–D",None,
               "303rd Bomb Group Association",None,"Alphabetical Dumond entry describes Lloyd T., not Eugene C.",C),
        source(P+"uml","https://www.uml.edu/docs/Alumni-Magazine-Spring-2021_tcm18-339926.pdf#page=34",
               "UMass Lowell alumni magazine",None,"University of Massachusetts Lowell","2021",
               "PDF image 34, distinct names in class notes; no finding on the indexed Betty Dumont",B),
        source(P+"dartmouth","https://archive.dartmouthalumnimagazine.com/article/1943/8/1/dartmouth-war-directory",
               "Dartmouth War Directory",None,"Dartmouth Alumni Magazine","1943-08",
               "Wartime alumni list names Charles D. Dumont, not the indexed Eugene L. Dumont",C),
        source(P+"iwg","https://www.archives.gov/iwg/reports/june-2000.html","Previously Classified OSS Records",None,
               "National Archives and Records Administration","2000-06",
               "German Foreign Office paragraph: only Dumont surname; not a George or Georges Dumont identification",B),
        source(P+"georgia","https://dlg.usg.edu/record/dlg_ggpd_y-ga-ba800-b-pa1-b1941-bsuppl-p",
               "Report of the State Auditor, year ended June 30, 1941, supplement","Georgia State Auditor",
               "Digital Library of Georgia","1941","Employee tabulation; differently initialized Dunahoo entry, no Ruth identification",A),
        source(P+"cornell","https://ecommons.cornell.edu/bitstream/1813/27983/1/085_01.pdf#page=54",
               "Cornell Alumni News, Volume 85, Number 1",None,"Cornell University Library","1982",
               "PDF image 54, alumni death notices; Reid B. Duncan, Cornell Ph.D. 1938; no appointment or military linkage here",B),
        dict(source(P+"yalefolder","https://ead-pdfs-new.library.yale.edu/1790.pdf#page=157",
                    "Guide to the Gertrude Stein and Alice B. Toklas Papers","Beinecke Rare Book and Manuscript Library","Yale University",None,
                    "Image 157, box 104, folder 2067, Lowell Dunham, 1939; a correspondent entry, not employment",B),
             archival_identifier="YCAL MSS 76, b. 104 f. 2067"),
        source(P+"jstor","https://www.jstor.org/stable/i40003171","Books Abroad, volume 14, number 4","Lowell Dunham, review byline",
               "University of Oklahoma / JSTOR","1940","Issue contents, printed pp. 426 and 428, reviews by Lowell Dunham; not payroll evidence",C),
        source(P+"dunham-paper","https://gateway.okhistory.org/ark:/67531/metadc1828915/m1/8/",
               "Dr. Dunham Gets Award for Service",None,"The Oklahoma Daily / Oklahoma Historical Society","1966-11-01",
               "Printed p. 6, image 8; Oklahoma academic role in 1966, not evidence of wartime appointment",C),
        source(P+"maryland","https://msa.maryland.gov/megafile/msa/transer/t5100/t5114/000000/000019/pdf/mdsa_t5114_19.pdf#page=109",
               "Maryland State Archives alphabetical name index",None,"Maryland State Archives",None,
               "PDF image 109, late index reference; no dated wartime work or independent identity evidence",A),
        dict(source(P+"aline","https://znaci.org/00001/294.pdf#page=134","The OSS in Spain during World War II",
                    "Aline, Countess of Romanones","National Archives and Records Administration, in The Secrets War","1992",
                    "Printed p. 126, participant recalls Robert Dunev in the OSS during the war; no pre-OSS employer",C),
             archival_identifier="The Secrets War, George C. Chalou, ed., pp. 122–128"),
        source(P+"dunev-thesis","https://oa.upm.es/68575/1/DANIELE_GENNAIOLI_b.pdf#page=88",
               "Dissertation on Spanish fashion and photography","Daniele Gennaioli","Universidad Politécnica de Madrid",None,
               "Image 88, postwar discussion of Robert Dunev's Spanish employment; cannot be moved before OSS",C),
    ]
    orgs = [dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("owi","c48b74b9-1a67-5480-bb47-8dd73d10abf4","Office of War Information"),
        ("custodian","de71eb32-a419-5bfb-ae90-d939d957e1ec","Office of Alien Property Custodian"),
    )]
    cases = {row:(name,box,"in_progress",n,identity,I if identity=="ambiguous" else R,None,reason,
                  f"Box {box}: {action}",("army",)+context,[])
             for row,(name,box,n,identity,query,reason,action,context) in HOLDS.items()}
    cases[3] = ("Roland E Dulin",203,"in_progress",1,"high_confidence","needs_temporal_review",None,
        "The rare name Roland Dulin appears in the 1944 European role and as the addressee of the 1945 China report. Independent citations to his authored China reports give Roland E. Dulin, matching the index. The 1925 payroll uses the same initialized name but does not give a birth year, signature or duty station to bridge the earlier employment.",
        "Box 203: verify the formal first OSS appointment, prior OWI role and any earlier federal service. Compare OWI RG 208 and the original 1930 Washington census, T626 roll 300, ED 1-282, sheet 26B, before attributing the directory lead or a newspaper employer.",
        ("army","senate","owi-guide","china-report","waseda"),[
            result("owi","OWI, Cairo","Office of War Information assignment; Cairo position title not stated",
                   "government_assignment","high",C,
                   "Left for OSS Morale Operations in the first week of June 1944; Cairo start date unknown","explicit_immediate",
                   "Eugene Warner’s 1945 OSS history says Roland Dulin came to Morale Operations from the Office of War Information in Cairo during the first week of June 1944.",
                   "The reporting officer explicitly identifies the previous affiliation. The online source is a transcription; no OWI job title, commissioning status, earlier OSS role or exact personnel-order date is inferred.",
                   ("warner",),("index","china-report","waseda","owi-guide"),end="1944-06",location=("Cairo",None,"Egypt"),immediate=True),
            result("custodian","Alien Property Custodian","Employee; title not listed (same-name payroll match)",
                   "employment","medium",A,
                   "Listed in the report for 1925 only; appointment and departure dates unknown","documented_prewar",
                   "The Alien Property Custodian’s report for 1925 lists Roland E. Dulin among its salaried personnel.",
                   "The exact initialized name is unusual but the payroll does not independently identify the wartime Dulin. This is a qualified early-employer attribution, not his final civilian job.",
                   ("payroll",),("index","senate","waseda"),field="named"),
        ])
    cases[35] = ("Robert Dunev",204,"in_progress",1,"high_confidence",R,None,
        "A firsthand OSS participant names the unusual Robert Dunev in the Spain station, and a modern scholarly study independently documents his later presence in Spain. This supports the filing identity, not earlier employment. The cited business roles are postwar.",
        "Box 204: request signed appointment and earlier occupational statement and compare OSS Spain administrative records. Do not treat wartime cover names or postwar companies as pre-OSS employment.",
        ("army","aline","dunev-thesis"),[])
    cases[38] = ("Lowell Dunham",204,"in_progress",1,"ambiguous",I,None,
        "The 1940 University of Oklahoma journal records a Lowell Dunham book reviewer and a Yale finding aid names a 1939 correspondent. Neither establishes employment or connects the literary scholar to this unnumbered OSS filing; the Army census has two literal candidates.",
        "Box 204: verify signed full name, dates, prior work and first posting. Use YCAL MSS 76, box 104, folder 2067 to test the scholarly candidate only after a separately dated link; do not backdate the postwar professorship.",
        ("army","yalefolder","jstor","dunham-paper"),[])
    bundle = assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=127)
    for doc in bundle["sources"]:
        doc["access_date"] = DATE
    for attempt in bundle["research_attempts"]:
        row = int(attempt["key"].rsplit("-",1)[1])
        if row in HOLDS:
            query = HOLDS[row][4]
        else:
            query = {3:"Roland E. Dulin/Roland Dulin; Cairo OWI, OSS posting, 1925 payroll, federal records and census leads",
                     35:"Robert Dunev; OSS Madrid, documented contemporary professional role and boundaries of postwar findings",
                     38:"Lowell/Lowell Elton Dunham; literal military names, Yale archival folder, 1940 byline and dated career"}[row]
        attempt.update(query_text=f"p. 127/{row}: {query}",query_variant_type="archival_and_identity_followup")
        if row != 3:
            attempt["rejection_reasons"] = "No earlier employer or duty established for the indexed person: " + attempt["research_notes"]
        else:
            attempt["rejection_reasons"] = "A 1930 census transcription is discovery-only. The original schedule was not reviewed. A 1940 society item concerns another person and is not employment evidence for Dulin."
    if len(bundle["research_attempts"])!=14 or len(bundle["claims"])!=2:
        raise ValueError("Recheck individual reviews and finding totals.")
    return bundle


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census"):
        parser.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        parser.add_argument("--"+flag,required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
