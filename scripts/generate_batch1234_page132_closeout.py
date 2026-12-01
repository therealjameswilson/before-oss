"""Close the first source inspections on page 132 and document Edson Jr.'s prior work."""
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

P = "b1234-p132-close-"
PAGE = 132
DATE = "2026-12-01"
OUT = ROOT / "research/evidence-page132-closeout_batch-1234_2026-12-01.json"
REVIEWER = "Before OSS: Edson chronology, documented study, and separately retained page 132 cases"
I, R, W, F = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found"
PRESS = {
 12:"sn91066782/1919-09-17/ed-1/?sp=1",
 14:"sn83020847/1940-09-05/ed-1/?sp=12 sn84024271/1941-07-17/ed-1/?sp=10 sn88078775/1940-01-04/ed-1/?sp=3 sn91068401/1940-09-17/ed-1/?sp=5 sn92070146/1940-09-24/ed-1/?sp=6",
 21:"sn83045462/1936-10-31/ed-1/?sp=9 sn84020323/1941-12-18/ed-1/?sp=7 sn89077295/1948-12-02/ed-1/?sp=13 sn90059182/1940-05-02/ed-1/?sp=12 sn95047211/1950-02-16/ed-1/?sp=1",
 22:"sn78002169/1943-07-28/ed-1/?sp=7 sn91068401/1940-05-20/ed-1/?sp=2 sn91070631/1907-05-03/ed-1/?sp=8 sn92070146/1939-02-14/ed-1/?sp=3 sn92073203/1946-07-25/ed-1/?sp=4",
 26:"sn83045462/1937-12-04/ed-1/?sp=3 sn83045462/1942-05-24/ed-1/?sp=35 sn87062224/1958-02-21/ed-1/?sp=16 sn87062224/1960-01-01/ed-1/?sp=5 sn87076554/1940-06-27/ed-1/?sp=3",
 32:"sn92051126/1907-09-23/ed-1/?sp=10",
}
CENSUS = {
 1:(0,0,0),3:(2,0,0),4:(2,1,0),6:(0,0,0),7:(0,0,0),12:(5,1,0),13:(5,1,0),14:None,
 17:(1,1,0),18:(0,0,0),19:(3,0,1),20:(1,0,0),21:(574,63,54),22:(502,48,24),25:(1,0,0),
 26:None,28:(0,0,0),30:(0,0,0),32:(6,0,0),33:(0,0,0),34:(0,0,0),36:(1,1,0),38:(0,0,0),
 39:(0,0,0),41:(0,0,0),42:(0,0,0),44:(11,0,0),46:(0,0,0),
}
HOLDS = {
 1: ("Diana T Edgerton",212,W,R,"Diana T./Diana Edgerton; wartime institutional and civilian occupation checks.",
     "No literal Army match or independently connected period workplace. Search results for different given names do not establish an alternate identity.",
     "Recover signed full T., locality and initial appointment. Seek a dated employment or enrollment record in the confirmed locality.",()),
 3: ("James Edminster",213,W,I,"James Edminster; same short field as the independently filed James H. entry; Army and wartime sources.",
     "Two literal Army names are available for the uninitialized given name; the comparison-only padded field gives no match. Sharing the short string does not independently establish that the two boxes refer to one person.",
     "Order the uninitialized Box 213 original and compare signed names, field type, dates, and duties with Box 212.",()),
 4: ("James H Edminster",212,W,I,"James H./James Edminster; private field, military and wartime employment comparison.",
     "One of two literal Army names gives H. The shared short field's padded comparison returned no hit. The Bates memorial concerns Noah Edminster, not this filing, and there is no independent employer or same-person bridge to Box 213.",
     "Read both originals separately. Identify the signed full H., nature of the short field, dated locality and first appointment.",("edminster-bates",)),
 6: ("Kay Edmonston",212,W,I,"Box 212 Kay Edmonston; Katherine, Catherine and Edmundston discovery spellings, wartime civilian records.",
     "No literal Army hit or uniquely connected civilian role. The corresponding Box 213 filing contains the same unnumbered name but supplies no other identifying information.",
     "Order the Box 212 file separately and compare signed given names and dates with the other original before accepting any link.",()),
 7: ("Kay Edmonston",213,W,I,"Box 213 Kay Edmonston, initial and spelling variants; compare with the separate Box 212 filing.",
     "The unnumbered name and Army result do not select this file over the competing Box 212 record. Search variants do not prove the signed given name or a work affiliation.",
     "Verify the Box 213 signature, dates and first duty, then compare the other file without borrowing its work history.",()),
 12: ("Charles F Edson",212,F,I,"Unnumbered Charles F. Edson; status of same-name official OSS correspondence and separate Jr. row.",
     "One of five literal Army names gives F. NARA's wartime letters omit a suffix, while an institutional membership register gives Charles Farwell Edson Jr. The separate Box 213 filing has a short field and explicit Jr.; the Box 212 original and unread 1919 press page do not independently identify a duplicate.",
     "Order both signed files and compare signatures, grade, dates and identifiers. Do not repeat the junior man's employer on this separate filing.",("edson-nara","edson-ascsa")),
 14: ("C H Edwards",212,F,I,"C. H. Edwards, Major, note British A; military gazette records and five saved newspaper pages.",
     "An initial-only row cannot enter the literal census. A 1946 Gazette names C. E. H. Edwards, with additional initials; it does not link that person to the OSS original. Five newspaper pages could not be inspected.",
     "Obtain full signed names, commissioned branch and rank dates. Compare dated British military records with an independently matching posting.",("edwards-gazette",)),
 17: ("Gwendolyn E Edwards",212,W,I,"Gwendolyn E./Gwendolyn Edwards, wartime staff-sergeant and branch searches.",
     "One literal Army name agrees on E. but the OSS row has no comparable private field or corroborating locality and first posting. The printed grade alone does not establish a branch or earlier employer.",
     "Verify the signed full E., branch and first Army or civilian appointment. Compare a second dated identity marker before using the candidate.",()),
 18: ("Heath Edwards",212,W,R,"Heath Edwards, 1940–43 war sources, press and employer searches.",
     "No literal Army hit and no period appointment or work independently linked to the original. Present-day name matches do not supply historical evidence.",
     "Request signed full name, first assignment and dated locality; do not adopt a recent same-name occupation.",()),
 19: ("Hiram E Edwards",213,W,I,"Hiram E./Hiram Edwards; period military and civilian-occupation sources.",
     "None of three Army names gives E.; one omits the middle. The unnumbered filing and accessible period sources do not identify a unique candidate or employer.",
     "Verify signed full E., first appointment and wartime locality, then seek one independent employment record.",()),
 20: ("Jacques C Edwards",213,W,I,"Jacques C./Jacques Edwards; Jacques and Jacques C. with period French and Army clues.",
     "The lone literal Army entry gives a different middle marker. No locality, branch or civilian appointment independently joins it to the OSS record.",
     "Verify signed name and C., documented locality and first duty; do not infer French nationality from the given name.",()),
 21: ("James W Edwards",213,F,I,"James W./James Edwards; 1936–50 newspaper pointers, military and occupation checks.",
     "Sixty-three of 574 literal Army names agree on W. and 54 omit the middle. None of five saved newspaper images opened and the common name gives no unique earlier workplace.",
     "Obtain full W. and at least two independent dated identity markers before using Army, press or employment evidence.",()),
 22: ("John H Edwards",213,F,I,"John H./John Edwards; prewar and wartime newspaper pointers, military and occupational comparison.",
     "Forty-eight of 502 literal Army names agree on H.; 24 omit it. Five saved newspaper images, including an early generational lead, were not accessible. None independently identifies this filing.",
     "Verify the signed full H., grade and wartime locality; reopen the dated newspapers using independent identity markers.",()),
 25: ("Dick Eerdmans",213,W,I,"Dick Eerdmans; Dirk or Richard lookup only as variants, U.S. and Dutch wartime sources and trade references.",
     "One literal Army name lacks an independently corroborated link. The Calvin name index distinguishes multiple Dick Eerdmans entries, and the Dutch archive separately lists Otto Dirk. No expansion of Dick or employment by the publishing company is documented for this OSS record.",
     "Find signed full name, branch, and locality. Compare the wartime card and contemporary occupational records before assigning a company or national service.",("eerdmans-calvin","eerdmans-na")),
 26: ("C M Effinger",213,F,I,"C. M. Effinger, initial variants, five saved press images, musician and Army history checks.",
     "Initials do not enter the literal Army census. The music archive documents Cecil Stanley Effinger's teaching and Army band career, not a match to C. M. Five saved newspaper pages did not open.",
     "Obtain signed complete C. and M. and dated first duty. Do not use the composer's Colorado College or orchestra roles without signed linkage.",("effinger-cu","effinger-full")),
 28: ("Denis Egan",213,W,R,"Denis/Dennis Egan, U.S., British and Irish war records and earlier occupation checks.",
     "No literal Army result and no supported variant, first assignment, or civilian job. Similar surnames in foreign-service records do not distinguish this case.",
     "Verify signed given-name spelling, nationality and first date, and seek a linked institutional or military record.",()),
 30: ("Egmont A Egerer",213,W,R,"Egmont A./Egmont Egerer, German-language wartime research and short protected field.",
     "No literal Army result. The short field is outside this comparison; similarly spelled military listings do not identify the initialized original or his employer.",
     "Verify full A., exact name spelling, language and field type; seek dated first assignment and employer evidence.",()),
 32: ("Arthur D Eggleston",213,F,I,"Arthur D./Arthur Eggleston, period Ithaca directory, separate veteran and journalism leads.",
     "None of six literal Army records gives D. The 1936 Ithaca street directory records that initialized name but no occupation. Separate soldier Arthur H. and Chronicle journalism leads lack a verified link, and the 1907 press image did not open.",
     "Verify the signed full D., dated locality and first duty; then compare the 1936 city and 1907 press records without conflating journalists and military namesakes.",
     ("eggleston-ithaca","eggleston-air","eggleston-press")),
 33: ("Hrant Eghiazarian",213,W,R,"Hrant Eghiazarian/Eghiazaryan and punctuation variants, period employment and wartime institutional checks.",
     "No literal Army result. The protected field is outside the checked formats, and unrelated Armenian names and variant spellings do not establish nationality, a branch, or civilian work for this filing.",
     "Verify signed Latin and original-script spellings, field type and first wartime duty before choosing institutional records.",()),
 34: ("Sophie D Egloff",213,W,R,"Sophie D./Sophie Egloff, U.S. and European period directory and occupation checks.",
     "No literal Army result; same-name and later business records do not substantiate an earlier employer or wartime identity for this original.",
     "Find signed complete D., period locality and earliest appointment; search records for the confirmed place and time.",()),
 36: ("Elmer C Ego",214,W,I,"Elmer C./Elmer Ego, dated compatibility check on the comparison-only padded Army lead.",
     "One literal Army entry gives C. The comparison-only padded field returns a compatible 1939 name but is not an exact field match. No independent marker bridges the original and the Army candidate or any entertainment-related employment.",
     "Verify short-field type, full C., age or locality and first posting before associating an Army date or civilian role.",()),
 39: ("Edgar L Ehlers",214,W,R,"Edgar L./Edgar Ehlers, military, institutional and dated occupational searches.",
     "No literal Army hit or linked earlier employment. A similar name appearing in a memorial or institution list is insufficient.",
     "Recover signed full L., reliable dated location and initial appointment before accepting a job or training affiliation.",()),
 41: ("Theodore Ehrenreich",214,W,I,"Theodore Ehrenreich, lieutenant, short field; Army, Paris medical credential and institutional chronology searches.",
     "No literal Army result. The NYU catalog names a Theodore Ehrenreich with a Paris medical credential, but it is postwar and the credential is not itself employment. No dated service or identity record links that doctor to this OSS lieutenant.",
     "Compare the signed field and officer file with independent degree and service records. Obtain dated prewar employment before attributing a civilian medical role.",("ehrenreich-nyu",)),
 42: ("Ado H Ehrentamm",214,W,R,"Ado H./Ado Ehrentamm, Ehrentam search spelling and possible Estonian archive search.",
     "Neither the literal Army name nor the padded field gives a hit. The surname spelling does not establish nationality, a prior branch or employer.",
     "Check full H., name in the original language, signed field and first appointment; only then narrow to a national archive.",()),
 44: ("Joseph Ehrlich",214,W,I,"Joseph Ehrlich, common name, WWII service comparators and earlier occupation searches.",
     "Eleven literal Army names cannot be distinguished using this unnumbered filing. The independently identified Murray Ehrlich radio category and military history are irrelevant to Joseph.",
     "Require two independent identifiers beyond the name: signed first assignment, dated locality, branch or age before attributing work.",()),
 46: ("Millard N Ehrman",214,W,R,"Millard N./Millard Ehrman and Ehrmann discovery spellings, period directory and government chronology.",
     "No literal Army result or independent wartime work record supports this exact initialized filing. Searches returning other Millard or Ehrman entries do not establish variants or affiliation.",
     "Check signed full N., surname spelling, locality and first assignment before reopening namesake records.",()),
}

def build(db, comparison, census, started, completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"], census["army_records_audited"], census["source_page"]
    )!=(*pin,PAGE) or datetime.fromisoformat(started)>datetime.fromisoformat(completed):
        raise ValueError("Use pinned page 132 inputs and ordered timestamps.")
    pending=select_gaps(db,page=PAGE,limit=46)
    if pending["people_matching"]!=28 or {p["row_in_page"] for p in pending["people"]}!=CENSUS.keys() or HOLDS.keys()|{13,38}!=CENSUS.keys():
        raise ValueError("Recheck exactly 28 remaining page 132 profiles.")
    prior=db.execute("""SELECT s.source_row_number,a.source_adapter,a.outcome,a.sources_reviewed
        FROM source_records s JOIN person_source_links USING(source_record_id)
        JOIN research_attempts a USING(person_id) WHERE s.source_page=?""",(PAGE,)).fetchall()
    for row, expected in CENSUS.items():
        d=census["counts_by_printed_row"].get(str(row))
        actual=None if d is None else (sum(d.values()),d.get("middle_agrees",0),d.get("middle_absent",0))
        prev=[(a,b,c) for r,a,b,c in prior if r==row]
        if actual!=expected or prev!=[("loc","candidate_found" if row in PRESS else "no_result",0)]:
            raise ValueError(f"Recheck name census and previous discovery at {PAGE}/{row}.")
    compared={r["row"]:(r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
        for r in comparison["rows"] if r["page"]==PAGE and r["row"] in CENSUS}
    if compared!={3:("seven_digit_zero_padded_lead",True,0),4:("seven_digit_zero_padded_lead",True,0),
                 36:("seven_digit_zero_padded_lead",False,1),42:("seven_digit_zero_padded_lead",False,0)}:
        raise ValueError("Recheck applicable exact and padded comparisons.")
    elmer=next(r for r in comparison["rows"] if (r["page"],r["row"])==(PAGE,36))["matches"][0]
    if (elmer["name_alignment"],elmer["army_entry_date_code"])!=("name_agrees","241139"):
        raise ValueError("Recheck the date of the compatible padded lead without accepting it.")
    distinct=db.execute("""SELECT source_row_number,person_id,length(serial_number_normalized),box_number
        FROM source_records JOIN person_source_links USING(source_record_id)
        WHERE source_page=? AND source_row_number IN (3,4,6,7,12,13) ORDER BY 1""",(PAGE,)).fetchall()
    if len({x[1] for x in distinct})!=6 or [(a,c,d) for a,b,c,d in distinct]!=[
        (3,7,213),(4,7,212),(6,None,212),(7,None,213),(12,None,212),(13,6,213)]:
        raise ValueError("Keep separate the Edminster, Edmonston and Edson original groups.")
    for row,paths in PRESS.items():
        found=db.execute("""SELECT c.candidate_url,c.match_assessment FROM source_records s
            JOIN person_source_links USING(source_record_id) JOIN candidate_matches c USING(person_id)
            WHERE s.source_page=? AND s.source_row_number=? AND c.candidate_type='source'""",(PAGE,row)).fetchall()
        if sorted(found)!=sorted(("http://www.loc.gov/resource/"+p,"unreviewed") for p in paths.split()):
            raise ValueError(f"Recheck the saved press pointers at {PAGE}/{row}.")
    idx,army,*_=official()
    docs=[
      dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=132",archival_identifier="RG 226, Entry A1-224, boxes 212–214",
           locator="Printed p. 132 and distinct Edminster, Edmonston and Edson originals; protected fields withheld"),
      dict(army,key=P+"army",locator="Pinned Army literal name census and separate padded-field checks"),
    ]
    for k,url,title,author,repo,when,loc,quality,ident in (
      ("edson-wisc","https://history.wisc.edu/people-main/in-memoriam/",
       "Memorial resolution: Charles Farwell Edson",None,"University of Wisconsin–Madison, Department of History",None,
       "Charles F. Edson section dates 1938 assistant professorship, Harvard studies and three-year wartime Army interruption",A,None),
      ("edson-stanford","https://classics.stanford.edu/sites/classics/files/classic_dept._newslateer_autumn_1989.pdf#page=11",
       "Charles Farwell Edson ’29, In Memoriam",None,"Stanford University Department of Classics","1989",
       "PDF image 11, reprinted American Philological Association memorial gives 1929 Stanford degree and independent institutional publication of the career account",B,None),
      ("edson-nara","https://www.archives.gov/iwg/declassified-records/rg-226-oss/entry-211.html",
       "Records of the Office of Strategic Services: Entry 211","Office of Strategic Services","National Archives and Records Administration","1945",
       "Entry 211, folder 2; original memoranda described for January 11 and February 20, 1945, from Charles F. Edson, OSS Athens and Captain, Army of the United States",A,
       "NARA RG 226, Entry 211, folder 2"),
      ("edson-ascsa","https://www.ascsa.edu.gr/index.php/archives/history-of-the-american-school-1939-1980-appendices",
       "History of the American School 1939–1980: Appendices",None,"American School of Classical Studies at Athens",None,
       "Members of the School table lists Charles Farwell Edson Jr., 1935–1938; separate later committee listings",B,None),
      ("edson-ias","https://www.ias.edu/scholars/charles-farwell-edson",
       "Charles Farwell Edson: Scholars",None,"Institute for Advanced Study",None,
       "Visit chronology begins after the war, not an earlier employer",B,None),
      ("edminster-bates","https://www.bates.edu/magazine/back-issues/y2007/spring07/postcards-from-bates/vital-statistics/obituaries-5/",
       "Obituaries: Noah Israel Edminster",None,"Bates Magazine","2007",
       "Education-career item for a differently named veteran",B,None),
      ("edwards-gazette","https://www.thegazette.co.uk/London/issue/37635/supplement/3369/data.pdf#page=1",
       "London Gazette, supplement 37635",None,"The London Gazette","1946-07-02",
       "p. 3369 names C. E. H. Edwards with extra initials not established for this filing",A,None),
      ("eerdmans-calvin","https://www.calvin.edu/hh/Banner/1945-1954%20A-Hel.pdf#page=387",
       "Personal Announcements in The Banner",None,"Calvin University, Heritage Hall",None,
       "PDF image 387, multiple Dick Eerdmans entries; no employer or OSS determination",B,None),
      ("eerdmans-na","https://www.nationaalarchief.nl/onderzoeken/index/nt00475/AE693507",
       "Otto Dirk Eerdmans index entry",None,"Nationaal Archief (Netherlands)",None,
       "Named Otto Dirk, not independently the OSS Dick Eerdmans; institutional discovery pointer",A,None),
      ("effinger-cu","https://www.colorado.edu/amrc/sites/default/files/attached-files/AMRC-Effinger.pdf#page=2",
       "The Cecil Effinger music and personal papers, 1914–1990",None,"American Music Research Center, University of Colorado Boulder",None,
       "PDF images 2–3 document the composer's teaching, musical and Army band chronology, not independently OSS",B,None),
      ("effinger-full","https://www.musicanet.org/bdd/en/composer/3574-effinger--cecil-stanley",
       "Cecil Stanley Effinger",None,"Musica International",None,
       "Full given names of the composer; not the indexed C. M. initials",C,None),
      ("eggleston-ithaca","https://www.tcpl.org/sites/default/files/content/archive/ICD_1936_StreetDir.pdf#page=47",
       "Ithaca directory, 1936: street index",None,"Tompkins County Public Library","1936",
       "Printed p. 337, Arthur D. Eggleston; no named employer, address not reproduced",C,None),
      ("eggleston-air","https://100thbg.com/personnel/?personnel_id=1469",
       "S/Sgt Arthur H. Eggleston",None,"100th Bomb Group Foundation",None,
       "Separate WWII veteran with H. middle initial, not independently this filing",B,None),
      ("eggleston-press","https://digicoll.lib.berkeley.edu/record/181981/files/cubanc_35_2_01241954ta.pdf#page=2",
       "National Security and Fair Play Committee Mailing List, 1945",None,"The Bancroft Library, University of California, Berkeley","1945",
       "PDF image 2 names an uninitialized Arthur Eggleston at the Chronicle; not a verified identity or pre-OSS date",B,None),
      ("egri-jm","https://s3.amazonaws.com/tjmassets/20210331_ModernLook_PressChecklist_Screen.pdf#page=3",
       "Modern Look: Photography and the American Magazine, press checklist",None,"The Jewish Museum","2021",
       "PDF image 3 credits the February–March 1939 cover of PM to uninitialized Charles Egri",B,None),
      ("egri-oral","https://www.aaa.si.edu/download_pdf_transcript/ajax?record_id=edanmdm-AAADCD_oh_213439#page=3",
       "Ted Egri oral history interview","Ted Egri, interviewee","Smithsonian Archives of American Art",None,
       "PDF images 3–4 distinguish his brother Charles and the WPA context; do not assign family work to the candidate",B,None),
      ("egri-1946","https://www.drleslieproject.com/ADGallery/ADGallery.shtml",
       "The A-D Gallery",None,"The Dr. Leslie Project",None,
       "Four Veterans exhibit lists Charles Egri without a middle marker or wartime branch",C,None),
      ("ehrenreich-nyu","https://archives.med.nyu.edu/_flysystem/fedora/nyumed_1381_OBJ.pdf#page=21",
       "NYU School of Medicine and Post-Graduate Medical School announcement, 1968–1969",None,
       "NYU Health Sciences Library and Archives","1968",
       "PDF image 21 gives Theodore Ehrenreich a Paris medical credential in a postwar catalog, not a prewar employer",B,None),
    ):
        d=source(P+k,url,title,author,repo,when,loc,quality)
        if ident:
            d["archival_identifier"]=ident
        docs.append(d)
    orgs=[dict(supplied_organization(db,k,oid,n),key=P+k) for k,oid,n in (
        ("wisc","4a1a13c4-1aee-5ab1-ac44-16b7a037b7d4","University of Wisconsin-Madison"),
        ("harvard","45ddf347-21c6-59f5-a8ae-517418adf941","Harvard University"),
        ("stanford","2b05bfc1-4598-5b0d-bc4b-ade3188a467c","Stanford University"),
    )]
    name="American School of Classical Studies at Athens"
    old=db.execute("SELECT organization_id FROM organizations WHERE canonical_name=? ORDER BY organization_id",(name,)).fetchall()
    if len(old)>1:
        raise ValueError("Choose a documented canonical Athens school record without merging historical organizations.")
    orgs.append(dict(supplied_organization(db,"ascsa",old[0][0],name),key=P+"ascsa") if old else
        dict(key=P+"ascsa",canonical_name=name,historical_name=name,organization_type="research institute",
             sector="academia_and_research",city="Athens",country="Greece",
             normalization_notes="Membership for research or study is not employment."))
    cases={r:(name,box,old,1,"ambiguous" if state==I else "unresolved",state,None,reason,
               f"Box {box}: {follow}",("army",)+context,[])
           for r,(name,box,old,state,query,reason,follow,context) in HOLDS.items()}
    cases.update({
      13: ("Charles F Edson Jr.",213,W,1,"high_confidence","documented_prewar_employer_found",["Charles Farwell Edson Jr."],
           "The American School's historical record supplies the full distinctive name and suffix. Wisconsin's memorial links the academic career to an Army interruption; the 1945 NARA records identify Captain Charles F. Edson's OSS work in Athens. Keep the unnumbered, unsuffixed Box 212 filing distinct.",
           "Box 213: obtain the original appointment and Army orders, identify the first wartime unit and effective OSS transfer, and compare both signed Edson folders before any merge.",
           ("army","edson-ias"),[
        result("wisc","University of Wisconsin","Assistant professor of history","employment","confirmed",A,
           "Appointed in 1938; wartime Army service interrupted university teaching; exact leave and first Army dates unknown",
           "documented_prewar",
           "Wisconsin's memorial records Charles F. Edson's 1938 appointment as assistant professor of history and the interruption of his faculty service by Army duty in World War II.",
           "This is the last documented civilian employer before Army service. NARA places him with OSS by 1945 but neither source establishes a direct university-to-OSS transfer.",
           ("edson-wisc",),("edson-stanford","edson-ascsa","edson-nara"),start="1938",last=True,
           location=("Madison","Wisconsin","United States")),
        result("harvard","Harvard University","Graduate student in history","student","high",B,
           "Graduate degrees in 1931 and 1939; exact attendance start unknown","documented_prewar",
           "The university and classics memorial records identify Harvard graduate study, including his 1939 doctorate.",
           "Degree chronology is not evidence of employment at Harvard or a continuous period of residence.",
           ("edson-wisc","edson-stanford"),end="1939",location=("Cambridge","Massachusetts","United States")),
        result("stanford","Stanford University","Undergraduate student","student","high",B,
           "Bachelor's degree recorded in 1929; start date not established","documented_prewar",
           "Stanford's classics memorial and Wisconsin's faculty memorial both report his 1929 undergraduate degree from Stanford.",
           "Degree and attendance are not a job; no precise beginning date is asserted.",
           ("edson-stanford","edson-wisc"),end="1929",location=("Stanford","California","United States")),
        result("ascsa","American School of Classical Studies at Athens","Member of the School","professional_affiliation","high",B,
           "Listed as a member 1935–1938, separate from later committee service","documented_prewar",
           "The American School's membership register lists Charles Farwell Edson Jr. for 1935–1938.",
           "Membership is an earlier research affiliation and does not establish a paid position or first OSS branch.",
           ("edson-ascsa",),("edson-wisc",),start="1935",end="1938",location=("Athens",None,"Greece")),
      ]),
      38: ("Charles N Egri",214,W,1,"probable",I,None,
           "The Jewish Museum gives an early design credit to Charles Egri, and the gallery history lists a designer of that name in a veterans exhibition. The Smithsonian oral history supplies family context, but none independently ties the designer to the initialized OSS filing.",
           "Box 214: verify full N., the dates and branch of military service, and an independent biographical or work identifier before using the design credit.",
           ("army","egri-oral","egri-1946"),[
        result(None,None,"Magazine-cover designer — candidate only","professional_affiliation","medium",B,
           "Artwork dated February–March 1939 for the uninitialized candidate","documented_prewar",
           "The Jewish Museum checklist attributes a 1939 PM magazine cover to Charles Egri.",
           "A credit does not identify a payroll employer, and the sources do not corroborate the middle N. or an OSS assignment.",
           ("egri-jm",),("egri-oral","egri-1946")),
      ]),
    })
    bundle=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for d in bundle["sources"]:
        d["access_date"]=DATE
    for d in (*bundle["claims"],*bundle["affiliations"]):
        if d["key"].startswith(P+"38-"):
            d["publication_status"]="needs_review"
    direct={13:"Charles Farwell Edson Jr.; Wisconsin faculty appointment, Stanford and Harvard study, Athens membership and NARA wartime records.",
            38:"Charles N./Charles Egri; compare 1939 design credit, Smithsonian oral history, and veterans exhibition."}
    for a in bundle["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[-1])
        a.update(query_text=f"p. {PAGE}/{row}, {cases[row][0]}: "+(HOLDS[row][4] if row in HOLDS else direct[row]),
                 query_variant_type="archival_and_identity_followup",rejection_reasons=cases[row][7])
        if row in PRESS:
            a["last_error_redacted"]=f"{len(PRESS[row].split())} saved public newspaper page request(s) inaccessible; not counted as reviewed."
    if len(bundle["research_attempts"])!=28 or len(bundle["claims"])!=5:
        raise ValueError("Recheck 28 inspected profiles, four publishable findings and one held candidate.")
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
