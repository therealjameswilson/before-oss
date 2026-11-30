"""Save the remaining individual first reviews on printed page 243."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1153-p243-closing-"
OUT = ROOT / "research/evidence-page243-closing_batch-1153_2026-11-30.json"
I = "needs_identity_review"
R = "requires_archival_review"
PAIR = "p243-stanley-kazinauskas-b617"

# Each first outcome distinguishes what was actually checked, why no stronger
# claim is warranted, and what the original folder could resolve.
CASES = {
    4: ("Isabel Kaveney",394,R,"unresolved",
        "Exact name; Isabel/Isabelle and Kaveny/Kavaney; 1911 Chicago directory and institutional searches.",
        "The Chicago directory’s spelling variant predates OSS by decades and supplies no second identifier. Neither it nor the unrelated Kavanaugh results identify the indexed person.",
        "Use the full name and residence or duty station in Box 394 to select a dated directory or personnel record."),
    6: ("Michael Kavourias",394,I,"probable",
        "Army comparison by rare name and single-deletion diagnostic; Greek group rosters; Michael N. Kavourias in the Calverton transcription.",
        "One single-character deletion would reconcile the longer printed field to the only compatible Army name. The roster check did not independently provide an OSS linkage, and the cemetery transcription cannot repair the index.",
        "Compare the field and N. initial against the original Box 394 record; then locate the employer behind the possible occupation."),
    7: ("Taro Kawa",394,I,"probable",
        "Exact name in Bard’s December 1944 student paper, July 1945 Pacific Citizen, UCLA resettlement study, and archived Japanese-American histories.",
        "The historical sources identify an exact-name Bard graduate and Enbun Company store operator. They do not identify his relationship to this unnumbered OSS filing. Withhold the school and business from the profile pending a bridge.",
        "Check whether Box 394 is a personnel or other reference filing and look for a signed name, birthplace or dated appointment tied to the sources."),
    9: ("William T Kawai",394,I,"probable",
        "Initialized and uninitialized name; Army full-name census, MIS language-school and Densho search.",
        "One Army listing has the same initial; one lacks it and two differ. No identifying field is printed and no named language-school or OSS record separates the candidates.",
        "Compare the initial, home region and actual Army or Navy branch in Box 394 before using the dated Army category."),
    10: ("Yoshitoru Kawanoto",394,R,"unresolved",
         "Printed name; Yoshitora and Kawamoto search aliases; wartime Japanese-American archive and contemporary source check.",
         "No dated candidate corroborates the printed given name and spelling together. The related-looking surname in other wartime records does not justify changing the entry or linking it to the next row.",
         "Transcribe the signed name and any original-script form from Box 394 and identify the dated function of the file."),
    11: ("Yuji Kawanoto",394,I,"ambiguous",
         "Printed name and Kawamoto search alias; Densho’s May 1946 Nisei Weekender and official archive discovery.",
         "The accessible 1946 source records a differently spelled name. It does not establish that person as the 1940s OSS-indexed Yuji Kawanoto. The preceding Yoshitoru entry is independent.",
         "Check the signed surname and date/place fields in Box 394 before adopting a reading or attaching an affiliation."),
    12: ("George M Kaydoough",394,R,"unresolved",
         "Exact and variant Kaydough/Kaydoogh searches combined with the lieutenant grade; Army name census.",
         "The generic lieutenant label does not select a branch or country. No reviewed variant supplies a dated same-person service record.",
         "Request the signed name, branch and appointment or cover sheet from Box 394; search the resulting unit separately."),
    14: ("James A Kaylor",394,I,"ambiguous",
         "Distinct A. initial; 1944 casualty-era memorial sources and Army census; compare the adjacent S. filing.",
         "Two A. entries occur in the Army name census, and the Blairsville memorial is not independently tied to either the index or an OSS assignment. The London and purchasing interview concerns an S., not an A.",
         "Check an original service identifier or personnel-file cross-reference in Box 394. Do not apply the neighboring Kaylor’s employment."),
    15: ("James S Kaylor",394,I,"probable",
         "Name and field comparison; wartime Cairo board interview CXIV; Washington Post obituary and period SEC company name.",
         "The direct interview identifies the exact initialized name and the Washington Post agrees on OSS duty in London. The protected index field has not been reconciled to the interview or the available Army candidate.",
         "Request the original Box 394 folder and London appointment documents for a second index identifier and first OSS date."),
    18: ("Elfriede Kayser",394,I,"ambiguous",
         "Exact name in German institutional and archival searches; Elizabeth/Elfriede and Kaiser name variants.",
         "The similar names found in German records lack an OSS appointment link and cover distinct people. The indexed row supplies no independent grade, branch or other discriminator.",
         "Locate person-specific correspondence, a signed name, or the country and organizational role in Box 394."),
    19: ("Fredrik Kayser",394,I,"ambiguous",
         "Printed lieutenant grade and truncated Netherlands note; Norwegian Industrial Workers Museum and Norwegian national encyclopedia.",
         "The Norwegian wartime veteran is documented, but the museum evidence does not reconcile the printed country note and rank. The similarly named furniture designer’s cited positions are postwar and are not evidence of the indexed person’s history.",
         "Request the original national-service and transfer paperwork in Box 394 before deciding whether the filing is Dutch, Norwegian, or a separate liaison case."),
    20: ("Ralph H Kayser",394,I,"probable",
         "Initialized Ralph H. and Kaiser variants; Army name census and wartime service searches.",
         "The initialized Army name is not linked to the numberless index; two more given/surname hits disagree on the initial. There is no independent corroboration for a civilian career.",
         "Find the service identifier, branch, and prior work or study declaration in Box 394."),
    22: ("Elia Kazan",394,I,"ambiguous",
         "Exact name, federal theater and contemporary film archives, Columbia finding aid, and OSS/COI connection checks.",
         "Institutional theater sources document the famous namesake’s career, not his status in this file. The records that mention OSS personnel alongside him refer to other people. No film employer is attributed.",
         "Identify whether Box 394 is an appointment file, a reference file for someone of the same name, or a different person."),
    24: ("Stanley Kazinauskas",394,I,"ambiguous",
         "OSS memoir’s named Stanley Kazinauskas, CIA historical review of the memoir, Army name census, and comparison of the two printed rows.",
         "The memoir provides an OSS namesake, not a pre-OSS occupation or evidence selecting Box 394 over Box 392. No second independent identifier distinguishes the two filings.",
         "Pull both boxes and compare identifiers, dates, and any cross-reference before merging or attributing the memoir."),
    25: ("Stanley Kazinauskas",392,I,"ambiguous",
         "Printed Box 392 versus Box 394; named participant in the Bizic/Kosky memoir and CIA review of that project.",
         "The separate Box 392 placement is printed evidence. The wartime memoir does not say which folder is the subject’s or identify what he did before OSS.",
         "Inspect Box 392 separately for prior Army unit, enlistment date and any face sheet referring to Box 394."),
    26: ("Norbert R Kazmierczak",394,I,"ambiguous",
         "Exact and diacritic-restored surname; pinned Army field and given/surname census; New York State Military Museum comparison.",
         "The printed field returns no exact Army match. The two given/surname entries either have a different initial or none; the historic New York roster records different names.",
         "Check middle initial, printed field, and Army unit in Box 394; do not transfer a candidate’s work code."),
    27: ("Albert P Kazukonis",394,I,"probable",
         "Initialized name in Stonehill College’s Bauman finding aid and trade history; Army census and OSS exact-name checks.",
         "The local radio service clue is later than OSS and has no surviving cross-reference to the index entry. A postwar electronics trade is not automatically prewar work.",
         "Look for dated wartime radio training, a branch or an earlier employer in Box 394; rule out a namesake before using the Stonehill lead."),
    28: ("Marie L Kealy",395,R,"unresolved",
         "Exact initialized name, Marie/Mary Kealy variants, Maryland public finding aids and wartime department searches.",
         "Later names in Maryland indexes are not wartime identity or work evidence. The unnumbered row cannot be tied to a reliable dated employer.",
         "Request a signed or maiden name and the employing office or application in Box 395."),
    29: ("Walter G Kealy",395,I,"ambiguous",
         "Abbreviated-field and exact-name Army comparison; 1937 FBI bulletin and later institutional publications with senior/junior variants.",
         "The short field does not align to the exact-name Army record. The earlier bulletin and later junior names establish possible alternatives, not identity or a dated employer.",
         "Confirm suffix, birth year or service branch in Box 395. Do not transfer either the bulletin’s activity or the junior’s later employment."),
    30: ("John G Kearney",395,I,"ambiguous",
         "Exact initialized name, Kearny variant, Army full-name census, New York military roster and WWII archival searches.",
         "Two Army records share G., two lack a middle initial, and ninety-two have different initials. The shorter indexed field does not plausibly match either G. entry; neither supplies this person’s civilian occupation.",
         "Check the original field and one independent service or civilian identifier in Box 395. Keep the Kearney, Kearns and Kearny rows separate."),
    31: ("Robert W Kearns",395,I,"probable",
         "National Museum of American History finding aid and veterans correspondence locator; contemporaneous field search and Army name census.",
         "The Smithsonian names the exact initialized OSS veteran and identifies his 1943–45 drafting job. No digitized service number or second index marker was found to tie that biography directly to Box 395.",
         "Compare the Box 395 file with the Smithsonian’s Box 2, Folder 2 at the Archives Center and the July 1945 Army-to-OSS transition."),
    33: ("William Keas",395,I,"ambiguous",
         "Short-field diagnostics and full Army name census; National Cowboy & Western Heritage Museum historic boot order index.",
         "The Army William F. entry does not match the short field. The museum records two William F. entries at different times and gives no wartime identity link or employer.",
         "Compare middle name, location and actual service paperwork in Box 395 before using the Army observation."),
    34: ("Mary K Keating",395,I,"ambiguous",
         "Initialized name and Mary Keating variants; institutional WWII references, Army name census and directory discovery.",
         "A same-initial Army name and family-history leads do not link this unnumbered row. No original dated work or service document ties one candidate to the filing.",
         "Find either the expanded K. or a second service/workplace identifier on the Box 395 personnel or reference document."),
    38: ("Ruth F Keble",395,R,"unresolved",
         "Ruth F. Keble, Ruth Keble and Keeble variants; contemporary institutional and archival searches, including Keble College.",
         "The institutional hits use Keble as a college name or mention an unrelated Ruth. None supplies this person’s wartime identity or a dated employer.",
         "Identify the signed spelling, region and first appointment in Box 395; do not use college-name matches as person evidence."),
    39: ("Edwin W Keck",395,I,"ambiguous",
         "Short-field Army diagnostic, initialized and uninitialized variants and Clinton County wartime newspaper archive.",
         "The only Army W. entry does not match the shortened field, and a newspaper’s uninitialized Edwin Keck cannot distinguish him. Nearby Howard R. remains a separate person.",
         "Compare grade, field, and residence or unit in the Box 395 file before using either Army or newspaper detail."),
    41: ("Naida L Kee",395,R,"unresolved",
         "Exact printed name and Naida/Nadia variants; dated directory, institutional and wartime office search.",
         "No contemporary candidate supplies the printed name and a second identifiable detail. Modern namesakes are excluded.",
         "Read the personnel-file cover and application for the full middle name, office or station, then rerun a narrowed search."),
    44: ("Aden J Keele",395,I,"probable",
         "Aden/Aidan Keele and initialized spelling; Army census, institutional searches and later trade-periodical radio references.",
         "A later radio-periodical use of the distinctive given name is not independently linked to this filing or dated before OSS. It does not support a civilian employer or immediate assignment.",
         "Find the expanded J., unit and dated civilian statement in Box 395; do not infer wartime work from later radio involvement."),
    45: ("Laura E Keen",395,R,"unresolved",
         "Laura E. Keen, Laura Keen and Keene variants; wartime office/directories and Army census.",
         "Modern directory matches and different spellings do not supply any wartime link. No dated employer can be attached to this name alone.",
         "Confirm the middle name, historical spelling and appointment or location from the original Box 395 record."),
}


def links_for(db):
    rows = db.execute("""
        SELECT r.source_row_number,p.person_id,p.display_name,r.box_number,p.possible_duplicate_group
        FROM source_records r JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
        WHERE r.source_page=243 AND p.research_status='not_started'
    """).fetchall()
    if len(rows) != len(CASES) or {r[0] for r in rows} != set(CASES):
        raise ValueError("The saved page scope has changed; recheck first/previous attempt status.")
    for row, _, name, box, pair in rows:
        if (name,box) != CASES[row][:2] or (row in (24,25) and pair!=PAIR):
            raise ValueError(f"Index evidence or duplicate grouping changed at row {row}.")
    return {row:pid for row,pid,*_ in rows}


def build(people):
    idx, army, tech, codes = official()

    def doc(tag,*args,**extra):
        return dict(source(P+tag,*args),**extra)

    docs = [
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=243",locator="Printed page 243, 28 first reviews",
             archival_identifier="RG 226, Entry A1-224, boxes 392, 394, 395",rights_notes="Full protected fields omitted."),
        dict(army,key=P+"army",locator="Pinned Army Enlistment Records; nonexact comparisons do not change the printed source."),
        dict(tech,key=P+"tech",locator="PDF images 44–46, civilian occupation and Army entry date fields"),
        dict(codes,key=P+"codes",locator="PDF image 172, code 2-26, cooks outside private households"),
        doc("kaylor","https://digitalcollections.hoover.org/internal/media/dispatcher/331585/full#page=119",
            "OSS examination board interviews, Cairo","Office of Strategic Services","Hoover Institution Library & Archives","1944",
            "PDF image 119, printed p. 116, paragraph CXIV, purchasing section and London OSS posting",A),
        doc("kaylor-obit","https://www.washingtonpost.com/archive/local/1990/07/16/obituaries/1474e57f-5393-470a-beb6-31b5aa1bdcdb/",
            "Obituaries: James S. Kaylor",None,"The Washington Post","1990-07-16","Kaylor entry, Washington and London service",C),
        doc("sec","https://www.sec.gov/files/about/annual_report/1940.pdf",
            "Sixth Annual Report of the Securities and Exchange Commission","U.S. Securities and Exchange Commission",
            "U.S. Securities and Exchange Commission","1940","Printed p. 21, Washington Gas Light Company name",A),
        doc("kearns","https://sova.si.edu/record/nmah.ac.1406","Robert W. Kearns Papers: biographical note",
            "Archives Center, National Museum of American History","Smithsonian Institution",None,
            "NMAH.AC.1406, Biographical Note; Mercury Engineering drafting, 1943–1945, and 1945–46 service",
            B,archival_identifier="NMAH.AC.1406"),
        doc("kearns-vets","https://sirismm.si.edu/EADpdfs/NMAH.AC.1406.pdf",
            "Office of Strategic Services Veterans","Robert W. Kearns Papers","Smithsonian Institution","1991",
            "NMAH.AC.1406, Series 1, Box 2, Folder 2; finding-aid pointer only, folder not accessed",B),
        doc("kearns-obit","https://www.washingtonpost.com/archive/local/2005/02/26/accomplished-frustrated-inventor-dies/57015eb7-46eb-4f9f-bd60-4c0b98961bc0/",
            "Accomplished, Frustrated Inventor Dies","Matt Schudel","The Washington Post","2005-02-26",
            "Career section on early wartime service; no Mercury payroll evidence",C),
        doc("kavourias","https://interment.net/data/us/ny/suffolk/calverton/calverton-national-cemetery-records-kaa-kaz.htm",
            "Calverton National Cemetery records, Kaa–Kaz",None,"Interment.net, transcription of cemetery listing",None,
            "Michael N. Kavourias listing, wartime Army grade; contextual identity lead only",C),
    ]
    orgs = [
        dict(key=P+"wgl",canonical_name="Washington Gas Light Company",historical_name="Washington Gas Light Company",
             organization_type="gas distribution utility",sector="business_and_industry",city="Washington",
             state_or_region="District of Columbia",country="United States",
             normalization_notes="1940 SEC record establishes the historical corporate name. A gas distribution utility is not classified as an oil company."),
        dict(key=P+"mercury",canonical_name="Mercury Engineering Company",historical_name="Mercury Engineering Company",
             organization_type="engineering company",sector="engineering_science_and_technology",city="Detroit",state_or_region="Michigan",
             country="United States",normalization_notes="Use the Smithsonian’s historical name; no modern successor or automotive client is inferred."),
    ]
    def ref(key,support="supports",loc=None):
        return dict(source_key=P+key,support_type=support,locator_override=loc)

    claims, affiliations = [], []

    def qualified(row,tag,org,name,role,relation,claim,timing,refs,quality,*,start=None,end=None,last=False,basis="documented_prewar"):
        key = P+tag
        pid = people[row]
        _,box,_,_,_,identity,_ = CASES[row]
        affiliations.append(dict(key=key,person_id=pid,organization_key=P+org if org else None,
            organization_name_as_found=name,employer_name_status="named" if org else None,role_title=role,occupation=role,
            relationship_type=relation,start_date=start,end_date=end,date_precision=(
                "1943–1945, year precision" if row==31 else "Dated 1943 Army observation" if row==6 else "Civilian period; exact dates unknown"),
            last_civilian_pre_service=last,immediate_pre_oss=False,pre_oss_temporal_basis=basis,identity_confidence="probable",
            claim_confidence="medium",source_quality=quality,publication_status="publish_qualified",research_notes=timing))
        claims.append(dict(key=key+"-claim",person_id=pid,affiliation_key=key,
            claim_type="occupation" if relation=="unknown" else "last_civilian_pre_service" if last else "other_pre_oss_affiliation",
            claim_text=claim,evidence_paraphrase=claim,identity_match_assessment=identity,match_notes=identity,
            temporal_assessment=timing,claim_confidence="medium",source_quality=quality,publication_status="publish_qualified",
            sources=[ref("index","context_only",f"Printed p. 243, row {row}, Box {box}"),*refs]))

    qualified(6,"kavourias-cook",None,None,"Cook, except in a private household","unknown",
        "A probable Army match records the civilian category of cook outside a private household on January 20, 1943.",
        "The Army date falls after OSS was established, and this person's first OSS date and workplace are unknown; the near-match does not repair the index.",
        [ref("army",loc="January 20, 1943 entry; diagnostic comparison only"),ref("codes"),ref("tech","context_only"),ref("kavourias","context_only")],
        A,basis="temporal_relation_uncertain")
    qualified(15,"kaylor-purchasing","wgl","Washington Gas & Light","Purchasing section staff member","employment",
        "A wartime OSS interview for the probable match names the purchasing section of Washington Gas Light Company as James S. Kaylor’s civilian work.",
        "The interview reports work with OSS in London before his commission; the later obituary places Army service first. Neither dates the gas-company departure or exact first OSS assignment. The company is earlier employment only.",
        [ref("kaylor"),ref("kaylor-obit","context_only"),ref("sec","context_only")],A)
    qualified(31,"kearns-mercury","mercury","Mercury Engineering Company","Draftsman","employment",
        "The Smithsonian finding aid places the probable indexed Robert W. Kearns at Mercury Engineering Company in Detroit as a draftsman from 1943 to 1945.",
        "The finding aid places this job before 1945 military service and describes the OSS and successor assignments. The exact employment end and first individual OSS assignment dates are not given.",
        [ref("kearns"),ref("kearns-vets","context_only"),ref("kearns-obit","context_only")],B,start="1943",end="1945",last=True)

    updates, attempts = [], []
    source_counts = {6:4,7:5,11:3,14:3,15:5,19:4,22:4,24:4,25:4,26:3,27:3,28:3,29:4,30:3,31:5,33:3,39:3,44:3}
    for row,(name,box,status,identity,search,evidence,action) in CASES.items():
        person = people[row]
        updates.append(dict(person_id=person,identity_status=identity,identity_evidence=evidence,research_status=status,
            manual_review_required=True,archival_review_priority="high",next_action=action,
            **({"possible_duplicate_group":PAIR} if row in (24,25) else {})))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=person,source_adapter="manual_primary_source_review",attempt_number=1,
            started_at=DATE+"T12:46:12-05:00",completed_at=DATE+"T12:53:00-05:00",
            query_text=f"Printed p. 243/{row}, Box {box}, {name}: {search}",
            query_variant_type="index_archive_career_and_namesake_checks",outcome="source_reviewed",
            sources_reviewed=source_counts.get(row,2),research_notes=evidence,rejection_reasons=evidence,
            next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS evidence review: page 243 closeout",
                sources=[dict(s,access_date=DATE) for s in docs],organizations=orgs,affiliations=affiliations,claims=claims,
                person_updates=updates,research_attempts=attempts)


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    args = cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle = build(links_for(db))
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
