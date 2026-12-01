"""Record individual documentary checks and archival referrals for page 273."""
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

P = "b1183-p273-close-"
OUT = ROOT / "research/evidence-page273-closeout_batch-1183_2026-11-30.json"
REVIEWER = "Before OSS: page 273 disambiguation, early research careers and original-index checks"
I, R = "needs_identity_review", "requires_archival_review"
D = "D_correlative_or_secondary"

# Expected indexed name, box and literal name matches (total and agreeing
# middle), archival disposition, searches, result, and next question.
HELD = {
    1: ("Max V Lent",445,(1,0),I,"Max V. Lent / Max Lent; military sources and prewar directories",
        "The single literal Army candidate does not agree on V. Uncorroborated namesakes and much later notices do not establish his work.",
        "Verify full V., first dated posting and locality, and obtain earlier job or unit."),
    3: ("Edward Leon",446,(10,0),I,"First Edward Leon; paired index entries, ten Army names and wartime sources",
        "The first Edward Leon prints separately from row 4. The other row's Reserve comparison is not evidence for this original, and ten literal Army names cannot be distinguished without additional markers.",
        "Compare both signed T-4 filings, full names, first duties and localities; do not transfer work between them."),
    5: ("Martin Leon",446,(1,0),I,"First Martin Leon; Martin León / Leon, Martin; wartime and prior work",
        "One literal Army name is not corroborated by a printed middle, exact field, or dated posting. The first Martin Leon filing does not merge with the next row.",
        "Compare the first filing's signed full name and dates with the second original; then seek earlier work."),
    6: ("Martin Leon",446,(1,0),I,"Second Martin Leon; alternate accented spelling, wartime and civilian directories",
        "The literal Army comparison cannot distinguish the second uninitialed filing from the first; broad directory returns do not independently link a career to this row.",
        "Check whether a separate signed form or referenced attachment distinguishes this filing; preserve both originals."),
    7: ("Aline G Leonard",446,(0,0),R,"Aline G. Leonard / Aline Leonard; civilian work and institutional archives",
        "No literal Army candidate. Uninitialized institutional and period notices did not corroborate both the printed G. and a dated employer.",
        "Request the full G., place of hiring and prior institutional appointment or work declaration."),
    8: ("Arthur Leonard",446,(35,0),I,"Arthur Leonard; short field, Army and wartime Allied and civilian roles",
        "The short comparison returned no match, and 35 literal Army records have no middle in the index to distinguish them. Neither an Allied lead nor directory surname proves the identity.",
        "Obtain full signed name, service or civilian branch, and first dated locality before matching any earlier role."),
    9: ("Donald D Leonard",446,(39,1),I,"Donald D. Leonard / Donald Leonard; rosters, civilian employment and service",
        "Only one of 39 literal Army names agrees on D. Military and later same-name returns do not independently establish the signed D., assignment or earlier employment.",
        "Find independent date and locality corroboration along with the full middle name."),
    10: ("Elizabeth A Leonard",446,(2,0),R,"Elizabeth A. Leonard / Elizabeth Leonard; civilian office and early directories",
         "Neither of two literal Army names agrees on A. Other historical same-name entries did not identify the indexed civilian, her hiring office, or a dated employer.",
         "Verify full A., application locality and prior employer or occupation."),
    11: ("Helen M Leonard",446,(6,2),I,"Helen M. Leonard / Helen Leonard; wartime civilian records and earlier employer",
         "Two of six literal Army names agree on M.; a military name count alone does not identify this civilian. Civilian-office searches provided no independent dated match.",
         "Obtain the complete M., locality and signed dates before linking a civilian career or wartime service."),
    12: ("Hugh M Leonard",446,(10,1),I,"Hugh M. Leonard / Hugh Leonard; WWII Army, rosters and occupation",
         "One of ten literal Army names agrees on M. Wartime unit and modern occupational leads supplied no separate marker establishing the person and his earlier job.",
         "Compare signed service name and first unit with a distinct dated prior-work record."),
    13: ("Josephine F Leonard",446,(1,0),R,"Josephine F. Leonard / Josephine Leonard; civilian wartime and earlier community sources",
         "The one literal Army name does not agree on F.; period and genealogy matches do not show that a dated workplace belonged to this civilian.",
         "Verify full F., hiring locality and signed work or appointment dates."),
    14: ("Mariette L Leonard",446,(0,0),R,"Mariette L. Leonard / Mariette Léonard; civilian US and French variants",
         "No literal Army name. French surname and wartime index searches did not establish the mixed spelling, original first appointment or an earlier workplace.",
         "Check official spellings including any accents, full L., and the prior-work declaration."),
    15: ("Paul H Leonard",446,(45,4),I,"Paul H. Leonard / Paul Leonard; military assignments and civilian directories",
         "Four of 45 literal Army candidates agree on H. General roster and civilian records lack the distinct assignment and locality needed to match the earlier work.",
         "Check full H., first posting and earlier occupation in separate dated records."),
    16: ("Robert P Leonard",446,(169,4),I,"First Robert P. Leonard; paired original rows, military and work sources",
         "Four of 169 literal Army names agree on P. The grade is not supplied for this original filing; the captain's other row cannot identify it.",
         "Compare original forms, complete P., appointment or commission dates and a dated locality before linking any career."),
    17: ("Robert P Leonard",446,(169,4),I,"Second Robert P. Leonard; captain, military and civilian career",
         "Four of 169 literal Army names agree on P. Neither modern records nor wartime results independently verify this captain or identify his previous employment.",
         "Use the signed commission and a separate dated record to match P.; compare but do not merge the two originals."),
    18: ("Thomas B Leonard",446,(83,8),I,"Thomas B. Leonard / Thomas Leonard; military commission and service before OSS",
         "Eight of 83 literal Army names agree on B. A same-initial result without contemporary commission and a second marker does not prove earlier service or work.",
         "Verify commission, full B., dated station and pre-service job before assigning a career."),
    19: ("Thomas F Leonard",446,(83,7),I,"Thomas F. Leonard / Thomas Leonard; wartime rosters and historical work",
         "Seven of 83 literal Army names agree on F. Broader military returns do not independently place this exact person at a named pre-OSS workplace.",
         "Check full F. and original first posting or office, then match a dated civilian record."),
    20: ("William A Leonard",446,(201,13),I,"William A. Leonard / William Leonard; exact comparison and earlier commission",
         "No exact Army field hit. Thirteen of 201 literal Army names match A.; other offices and same-name rosters do not distinguish this officer.",
         "Verify the original field type, signed commission, full A., and a second dated identity marker."),
    21: ("William C Leonard",446,(201,15),I,"William C. Leonard / William C. Leonard Jr.; Army and official personnel chronology",
         "Fifteen of 201 literal Army names agree on C. The Defense POW/MIA Accounting Agency identifies a William C. Leonard Jr., but Junior is not printed here and the records offer no independent link to that case.",
         "Check full C., a documented suffix if any, service dates, and early work in the signed dossier."),
    23: ("John J Leone",446,(33,8),I,"John J. Leone / John Leone; distinct surnames, war service and employment",
         "Eight of 33 literal Army names agree on J. Neither same-name search returns nor other Leone filings establish the full middle name and previous role.",
         "Find full J., dated locality and recruiting route before transferring a work history."),
    24: ("Richard D Leone",446,(4,0),I,"Richard D. Leone / Richard Leone; wartime Army and earlier occupation",
         "None of four literal Army names agrees on D. Unit and after-service results did not match his original fields or date a prior job.",
         "Verify full D., first duty and independent earlier occupation or unit."),
    25: ("Rocco Leone",446,(5,0),I,"Rocco Leone; US and Italian search variants, Allied or civilian work",
         "Five literal Army names have no printed middle to resolve them. Recent Italian same-name news and broader WWII historical references do not establish the indexed person.",
         "Verify the signed name and locality, service branch if documented, and dated prior work."),
    26: ("Ralph J Leonette",446,(2,1),I,"Ralph J. Leonette / Ralph Leonette; WWII work and historical local press",
         "One of two literal Army names agrees on J. No contemporaneous job, signed original linkage or independent dated corroboration was established from press and obituary leads.",
         "Compare full J., locality and first service record with the earliest dated occupation statement."),
    27: ("Bing Song Leong",446,None,I,"Bing Song Leong / Bing-Song Leong / Bing Sung Leong; wartime Chinese-language and US records",
         "The compound given name is outside the literal Army census; that is not a negative enlistment finding. No namesake result verifies the precise romanization or an earlier workplace.",
         "Obtain signed name forms and, if documented, original script and wartime locality; do not infer a relation to Yausing Leong."),
    30: ("Marie E Leopard",446,(0,0),R,"Marie E. Leopard / Marie Leopard; civilian list and wartime employer",
         "No literal Army candidate. Period and institutional leads did not corroborate full E. or date a civilian appointment.",
         "Identify the full middle name, hiring office and dated prior occupation from signed material."),
    31: ("Louis Leopold",446,(5,0),I,"Louis Leopold / Louis Léopold / Louis E. Leipold; paired index records",
         "Five literal Army records have no printed middle here to distinguish them. The related-looking Louis E. Leipold entry appears at page 272/3 and has no corroborating exact-field match.",
         "Compare the separate signed documents in Boxes 444 and 446; do not normalize one original name into the other."),
    32: ("Clarence C Lepage",446,(0,0),R,"Clarence C. Lepage / Clarence LePage; earlier employment and Army documents",
         "No literal Army candidate; the classified Army grade does not identify an earlier unit, locality or civilian job.",
         "Verify signed surname spacing, full C., first Army duty and civilian work declaration."),
    33: ("F Lepage",446,None,I,"F. Lepage / F. Le Page; initial-only Allied, civilian and archive searches",
         "The given name is an initial, so the literal given-name census is inapplicable. Broader Allied records did not identify an independently corroborated expansion or earlier work.",
         "Recover the signed first name and first posting or appointment; preserve the unexpanded indexed spelling until verified."),
    34: ("Gilbert Lepage",446,(1,0),I,"Gilbert Lepage / Gilbert Le Page; French Allied records and earlier work",
         "One literal Army name cannot corroborate the Allied filing without another marker. Later theatre credits do not identify either the wartime person or pre-OSS work.",
         "Verify country, full signed name and wartime branch, then seek a dated earlier appointment."),
    35: ("Jean R. Lepage Jr.",446,(2,0),I,"Jean R. Lepage Jr. / Jean R. Le Page; suffix-aware wartime and work records",
         "Neither of two literal Army names agrees on R. The printed suffix is not evidence that a different Jean LePage wartime record belongs here.",
         "Match a signed R. and Junior with posting and locality before selecting earlier work."),
    36: ("Maurice A Lepage",446,(1,1),I,"First Maurice A. Lepage; original paired records and WWII military or civilian namesakes",
         "One literal Army name agrees on A. The independently printed second lieutenant has a separate original filing; neither can be assigned the name-only role.",
         "Compare the signed original files and confirm whether distinct status, branch, dates or fields identify the first Maurice."),
    37: ("Maurice A Lepage",446,(1,1),I,"Second Maurice A. Lepage; lieutenant and exact-field negative",
         "The exact Army field is negative. One literal name agrees on A., but it does not independently identify the lieutenant or connect a prior civilian occupation.",
         "Verify full A., signed commission and first station; compare the first filing without transferring a role."),
    38: ("John Lepore",446,(10,0),I,"John Lepore / John LePore; WWII service, oral histories and work",
         "Ten literal Army names have no printed middle here to distinguish them. A military prisoner-of-war lead did not independently match the original or establish earlier work.",
         "Seek a full signed name, first branch or locality, and distinct dated evidence before adopting a military history."),
    39: ("Vincent J Lepore Jr.",446,(3,0),I,"Vincent J. Lepore Jr. / Vincent J. LePore; dated postings and earlier employment",
         "None of three literal Army names agrees on J. Neither broad wartime returns nor later notices corroborate both the middle information and the suffix.",
         "Check the full J. and documented suffix in signed orders, then compare earlier work."),
    41: ("Louis Lerie Jr.",446,(1,0),I,"Louis Lerie Jr. / Louis Lerie / Lérie; Army and period job sources",
         "One uninitialed literal candidate lacks a second independent identifier. Broader orthographic variants do not verify Junior or an earlier role.",
         "Check signed spelling, suffix, first posting and a separately dated work record."),
    42: ("Charles K Lerman",447,(2,0),I,"Charles K. Lerman / Charles Lerman; military, civilian and institutional sources",
         "Neither of two literal Army names agrees on K. The contemporary namesake search did not connect a prior job to this initialized index name.",
         "Verify signed K., hiring or duty location and a separate source for earlier work."),
    43: ("Harry A Lerner",447,(11,0),I,"Harry A. Lerner / Harry Lerner; wartime and prewar work records",
         "None of eleven literal Army names agrees on A. Later publishing and institutional namesakes otherwise lack a corroborated earlier link.",
         "Check the full A., roles and dates of first duty, and earlier workplace."),
    44: ("Samuel Lerner",447,(10,0),I,"Samuel Lerner / Sam or Sammy Lerner; wartime Army and film or radio trade",
         "Ten literal Army names cannot be distinguished from the uninitialed index entry. Film and radio namesakes lack the Army service evidence needed to tie them to the printed grade.",
         "Verify signed name and locality or posting with a second record before considering the entertainment leads."),
    45: ("Robert Leroux",447,(1,0),I,"Robert Leroux / Robert Le Roux; US and French service and earlier institutions",
         "One literal Army name has no middle or verified locality. French wartime and earlier civilian records with similar names do not resolve the original.",
         "Check signed spelling, earliest duty country and employer declaration before selecting a candidate."),
    46: ("Dewey T Leroy",447,(0,0),R,"Dewey T. Leroy / Dewey LeRoy; earlier work and WWII service",
         "No literal Army candidate. Locality and military searches did not corroborate the printed middle name or a dated role.",
         "Confirm the full T., surname spacing and signed first appointment or service; identify earlier work from the original."),
}

PENDING_DOCUMENTARY = {22:(0,0),28:(0,0),40:(0,0)}
SNYDER = ("https://www.cambridge.org/core/services/aop-cambridge-core/content/view/"
          "7E54DE7F5CAFD4C15E22C6EFD711465B/S1053837224000245a.pdf/"
          "div-class-title-carl-snyder-the-real-bills-doctrine-and-the-new-york-fed-in-the-great-depression-div.pdf#page=18")
FEDERAL = ("https://www.govinfo.gov/content/pkg/GOVPUB-GP3-0e3baa1f9d46653f07f84f51ded32ee6/"
           "pdf/GOVPUB-GP3-0e3baa1f9d46653f07f84f51ded32ee6.pdf#page=107")
NYPL = "https://nyplorg-data-archives.s3.amazonaws.com/uploads/collection/generated_finding_aids/mss922.pdf#page=84"
JOURNAL = "https://www.zaoerv.de/09_1939_40/9_1939_1_s_801_2_816.pdf#page=12"
ROSTER = "https://ossog.info/personnel.html"
MEMORIAL = "https://uswarmemorials.org/html/monument_details.php?MemID=1865&SiteID=1414&file=monument_details.php&page=1"
DPAA = "https://dpaa-mil.sites.crmforce.mil/dpaaProfile?id=a0Jt000001nzZgKEAU"


def validate_inputs(db,comparison,census):
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,273):
        raise ValueError("Use the pinned page 273 parameters.")
    rows={v["row"]:v for v in comparison["rows"] if v["page"]==273}
    if set(rows)!={2,4,8,20,37}:
        raise ValueError("Recheck the reviewed comparison scope.")
    for n,basis in ((8,"seven_digit_zero_padded_lead"),(20,"exact_eight_digit"),(37,"exact_eight_digit")):
        m=rows[n]
        if (m["comparison_basis"],m["shared_identifier"],m["matches"])!=(basis,False,[]):
            raise ValueError(f"Recheck comparison for 273/{n}.")
    for key,expected in (
        ("p273-edward-leon-b620",[(273,3,446),(273,4,446)]),
        ("p273-martin-leon-b620",[(273,5,446),(273,6,446)]),
        ("p273-robert-p-leonard-b620",[(273,16,446),(273,17,446)]),
        ("p273-maurice-a-lepage-b620",[(273,36,446),(273,37,446)]),
        ("p272-273-louis-e-leipold-leopold-b620",[(272,3,444),(273,31,446)]),
    ):
        group=db.execute("""
            SELECT s.source_page,s.source_row_number,s.box_number,l.person_id
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE p.possible_duplicate_group=?
            ORDER BY s.source_page,s.source_row_number
        """,(key,)).fetchall()
        if [r[:3] for r in group]!=expected or len({r[3] for r in group})!=2:
            raise ValueError(f"Recheck the separate filings in {key}.")
    pending={n for n, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=273 AND p.research_status='not_started'
    """)}
    if pending!=set(HELD)|set(PENDING_DOCUMENTARY):
        raise ValueError("Recheck all outstanding rows on source page 273.")
    for n,expected in {**{k:v[2] for k,v in HELD.items()},**PENDING_DOCUMENTARY}.items():
        v=census["counts_by_printed_row"].get(str(n))
        actual=None if v is None else (sum(v.values()),v.get("middle_agrees",0))
        if actual!=expected:
            raise ValueError(f"Recheck the name census for 273/{n}.")


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate_inputs(db,comparison,census)
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=273",
             archival_identifier="RG 226, Entry A1-224, Boxes 445–447",locator="Printed p. 273; protected fields withheld"),
        dict(idx,key=P+"index-272",stable_url=idx["stable_url"]+"#page=272",
             locator="Printed p. 272, row 3, Box 444: Louis E. Leipold"),
        dict(army,key=P+"army",locator="Page 273 limited original-field comparisons and literal name census"),
        source(P+"roster",ROSTER,"Office of Strategic Services Operational Groups: personnel list",None,
               "OSS Operational Groups historical website",None,"Company C list, William Leonardos, T/5",D),
        source(P+"memorial",MEMORIAL,"American War Memorials Overseas: OSS Greek Battalion",None,
               "American War Memorials Overseas",None,"Name roster of Company C, 2671st Special Reconnaissance Battalion; William Leonardos",D),
        dict(source(P+"snyder",SNYDER,"Carl Snyder, the Real Bills Doctrine, and the New York Fed in the Great Depression",
                    "Robert L. Hetzel; Thomas M. Humphrey; George S. Tavlas","Journal of the History of Economic Thought",
                    "2025-06","47(2), note 40, PDF images 18–19; Columbia and Brookings work",C),
             archival_identifier="DOI 10.1017/S1053837224000245"),
        dict(source(P+"federal",FEDERAL,"Monthly Catalog, United States Government Publications, May 1940",
                    "U.S. Government Printing Office","GovInfo","1940-05",
                    "Printed p. 717, PDF image 107; Y. S. Leong, National Research Project report E-12",A),
             archival_identifier="SuDoc FW 4.7:E-12 (item described)"),
        dict(source(P+"leresche-aid",NYPL,"Emergency Committee in Aid of Displaced Foreign Scholars records",None,
                    "New York Public Library, Manuscripts and Archives Division",None,
                    "Box 87, folder 58, 1940 correspondence listed under Armand Leresche",B),
             archival_identifier="NYPL mss922, box 87, folder 58"),
        source(P+"leresche-review",JOURNAL,"Zeitschriftenschau (review of international-law publications)",None,
               "Zeitschrift für ausländisches öffentliches Recht und Völkerrecht",None,
               "Vol. 9 (1939–1940), printed p. 812, PDF image 12: entry for Armand Leresche’s La Crise du Droit des Gens",C),
        source(P+"dpaa",DPAA,"Pfc. William C. Leonard Jr.: service member profile",None,
               "Defense POW/MIA Accounting Agency",None,"Original source identifies Junior; no match to the indexed filing is claimed",A),
    ]
    orgs=[
        dict(supplied_organization(db,"columbia","87e3d52a-9ace-512a-9677-e966b7fbd5e5","Columbia University"),key=P+"columbia"),
        dict(supplied_organization(db,"brookings","e2ef9b04-bb92-5209-8318-ed7ff5b7b067","Brookings Institution"),key=P+"brookings"),
        dict(key=P+"nrp",canonical_name="National Research Project (Work Projects Administration)",
             historical_name="National Research Project",organization_type="federal research project",sector="federal_government",
             city="Philadelphia",state_or_region="Pennsylvania",country="United States",
             normalization_notes="The 1940 government catalog uses Work Projects Administration. A report byline is not proof of federal employment."),
    ]
    cases={}
    for n,(name,box,c,status,query,reason,follow) in HELD.items():
        context={21:("dpaa",),31:("index-272",)}.get(n,())
        if c is not None:
            context=("army",*context)
        cases[n]=(name,box,"not_started",0,"ambiguous" if status==I else "unresolved",status,
                  None,reason,f"Box {box}: {follow}",context,[])
    cases[22]=("William Leonardos",446,"not_started",0,"high_confidence",R,None,
        "The uncommon exact name and technician fifth grade agree between the original filing and a Company C roster. The Greek Battalion memorial independently names him. These are wartime OSS context, not proof of another assignment that came first.",
        "Box 446: find signed original Army enlistment, previous unit, transfer chronology and civilian occupation before first duty.",
        ("army","roster","memorial"),[])
    leong=("The visual index reads Yausing Leong. Its uncommon sound-and-spacing variant matches Yau Sing Leong, "
           "the researcher described in the scholarly study; no independent signed name or OSS assignment was "
           "found to connect the economist and the original filing. The working history is a qualified candidate.")
    cases[28]=("Yausing Leong",446,"not_started",0,"probable",I,None,leong,
        "Box 446: confirm signed spacing and spelling, the economist’s first duty, and linkage to Columbia, Brookings or the federal project; do not infer a relation to the adjacent Leong entry.",
        ("army",),[
            result("columbia","Columbia University","Economics researcher (possible identity)","employment","medium",C,
                "Late 1920s and early 1930s, according to the study","documented_prewar",
                "The scholarly study reports that an economist named Yau Sing Leong worked at Columbia in the late 1920s and early 1930s.",
                "His research appointment is documented for the candidate, not tied independently to the OSS filing. No exact work dates or rank are given.",
                ("snyder",),field="named"),
            result("brookings","Brookings Institution","Economics researcher (possible identity)","employment","medium",C,
                "By 1933, when the institution published his economic study","documented_prewar",
                "The scholarly study says the same economist had moved to work at Brookings by the publication of his dissertation in 1933.",
                "The source describes work, not only publication, but does not give appointment terms. The OSS identity and any later transition require verification.",
                ("snyder",),field="named"),
            result("nrp","National Research Project","Copper-mining report coauthor (possible identity)","professional_affiliation","medium",A,
                "Report published February 1940","documented_prewar",
                "The contemporary federal catalog credits Y. S. Leong as a coauthor of a National Research Project report on copper mining.",
                "The coauthor byline is not proof of project payroll or oil-industry employment. Verify initials against signed records and the report's full credit before linking to the index.",
                ("federal",),("snyder",),start="1940-02",location=("Philadelphia","Pennsylvania","United States")),
        ])
    cases[40]=("Armand A Leresche",446,"not_started",0,"probable",I,None,
        "A contemporary legal review and an archival finding aid give the uncommon name Armand Leresche. Neither supplies the printed middle A., a location from the signed file, or the OSS appointment.",
        "Box 446: find the full A. and wartime hiring dates. Request NYPL box 87 folder 58 and a separately dated work or institutional appointment.",
        ("army","leresche-aid","leresche-review"),[])
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=273)
    by_source={s["key"][len(P):]:s["stable_url"] for s in docs}
    for a in b["research_attempts"]:
        n=int(a["key"].rsplit("-",1)[1])
        if n in HELD:
            a.update(query_text=f"Printed p. 273/{n}: {HELD[n][4]}; original index and bounded Army review.",
                     query_variant_type="archival_research_and_disambiguation",rejection_reasons=HELD[n][5])
        if n==22:
            a.update(rejection_reasons="Roster and memorial identify wartime service but do not date a prior job or posting.",
                     research_notes=a["research_notes"]+f" Reviewed {ROSTER} and {MEMORIAL}.")
        if n==40:
            a.update(rejection_reasons="Authorship and listed correspondence alone establish neither employment nor the printed middle.",
                     research_notes=a["research_notes"]+f" Reviewed {JOURNAL} and {NYPL}.")
        if n in (21,31):
            a["research_notes"]+=" Disambiguation source: "+by_source["dpaa" if n==21 else "index-272"]+"."
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for arg in ("database","comparison","name-census"):
        parser.add_argument("--"+arg,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
