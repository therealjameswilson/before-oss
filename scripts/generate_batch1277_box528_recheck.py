"""Document Minisini's earlier career, and revisit Box 528 identity and occupation evidence."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3
from zipfile import ZipFile

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_MEMBER, ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.audit_protocol_dispositions import audit_dispositions
from scripts.compare_reviewed_army_fields import compare
from scripts.count_army_name_candidates import count_candidate_prefixes
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1270_access_resolutions import TIMELINE,index_doc
from scripts.generate_batch1276_box527_recheck import ARCHIVE, HQ, IDENTITY, OCCUPATION, Case

DATE = "2026-12-01"  # Local New York research date.
PAGE = 323
BOX = 528
P = "b1277-box528-"
OUT = ROOT / f"research/evidence-box528-recheck_batch-1277_{DATE}.json"
NEGATIVE = "no_reliable_result_after_protocol"
FOUNDED = "documented_prewar_employer_found"
LUCIDI = "https://www.societaitalianastoriamilitare.org/quaderni/quad%201995.pdf"
NAVY = "https://www.marina.difesa.it/media-cultura/editoria/notiziario/Documents/2015/agosto/36.pdf"
ROLLS = "https://www.archives.gov/files/iwg/declassified-records/rg-226-oss/directors-microfilm-roll-list.pdf"

CASES = {
 12:Case("Henry E Minard",(0,0,0),"unresolved",ARCHIVE,
         "The printed CAF grade is an index clue but gives neither his predecessor agency nor occupation. Newspaper and directory variants did not identify this office or a dated prior role.",
         "Request the signed civil-service application, prior department/office, and appointment dates. Do not attach data from an earlier same-name record."),
 17:Case("Robert G Miner",(1,0,34),"ambiguous",IDENTITY,
         "One Army literal name-band entry agrees on G but the P-4 civilian index row does not have a linking protected field. Robert H. Miner is a distinct file, not a punctuation variant.",
         "Confirm the full middle name and civilian program from the signed jacket; test the G candidate only with independent corroboration."),
 18:Case("Robert H Miner",(2,0,33),"ambiguous",IDENTITY,
         "Two Army names agree on H, but the enlisted/Army file is not a complete officer register. Neither common-name return supplies the Lieutenant's commission or predecessor assignment; the six-digit field was not extended.",
         "Check signed branch and officer number before comparing the Box 100 officer-card surname range (Army roll 19, Navy roll 23 if applicable).",("hq",)),
 20:Case("John J Minich",(0,1,5),"unresolved",ARCHIVE,
         "The exact protected field yields no return and no literal Army candidate agrees on J. The Easton obituary index gives a John M. Minich, not this name.",
         "Check the signed reference, full middle name and unit. If Army, compare HQ roll 9; do not assign the John M. namesake.",("easton","hq")),
 21:Case("James M Minihe",(0,0,0),"unresolved",ARCHIVE,
         "The render confirms Minihe and M. Minihan, Minihane and reordered name discovery did not link a dated role to the filing.",
         "Request the signed spelling, branch or civilian grade, and previous affiliation before changing the displayed name."),
 22:Case("Eugeneis Minisini",(0,0,0),"high_confidence",FOUNDED,
         "The page prints Eugeneis. OSS Director's records repeatedly name Admiral Minisini in the wartime Italian delegation and Navy liaison records. The Italian Navy account identifies him as Eugenio Minisini and aligns his official title, delegation and U.S. location with the independently indexed OSS material. Lucidi's archive-based industrial history documents the earlier role and the May 1943 transition to consulting.",
         "Request his Box 528 jacket and the Entry 180 documents to distinguish OSS handling from a formal appointment, date the last Italian affiliation, and verify whether/when the Newport placement began.",("lucidi-prewar","lucidi-1943","navy-italy","navy-newport","oss-roll","oss-roll-late")),
 25:Case("Miller G Minor",(0,1,0),"unresolved",ARCHIVE,
         "The render puts Miller in the given-name cell. The comparison-only leading-zero candidate belongs to a different name; the one literal Army name has no middle initial. Neither is an accepted match.",
         "Obtain the signed original name order, branch and officer identifier. Use the corresponding HQ officer-card range only after branch confirmation.",("hq",)),
 27:Case("Jerome Minot",(1,0,0),"ambiguous",IDENTITY,
         "One Army exact-name candidate exists, but the uninitialed index row supplies no private identifier and Minot as a locality produces false positives. No earlier occupation is tied to this private first class.",
         "Confirm full given names, protected reference and unit; if Army, look for the morning report in HQ roll 9.",("hq",)),
 31:Case("George Mintz",(4,0,0),"ambiguous",IDENTITY,
         "Four literal Army names, an official 1940 New Jersey retail-license holder, and other wartime namesakes lack a link to the indexed lieutenant. The printed comparison-only leading-zero lead has no Army return. The licensing bulletin does not establish this person's earlier business.",
         "Use a signed middle name, branch and unit; compare the officer card against the New Jersey individual only if the identity evidence supports it.",("nj","hq")),
 33:Case("Louis A Mion",(0,0,1),"unresolved",ARCHIVE,
         "The only Army literal surname/given-name candidate has a different initial. The printed eight-character field is not an eligible all-digit Army comparison field. WO JG does not itself identify the branch.",
         "Confirm branch, full middle name and original warrant in the jacket; use only a service-appropriate warrant or officer register."),
 34:Case("Paul J Miramont",(0,0,0),"unresolved",ARCHIVE,
         "The exact eligible Army field has no match. The literal name band is empty and Miramonte and alternative punctuations did not identify a dated earlier occupation.",
         "Verify the printed reference and surname with signed papers; request first unit, previous work, and a related morning report if Army.",("hq",)),
 35:Case("Felix A Mirando",(0,0,0),"ambiguous",IDENTITY,
         "The FTC identifies Felix Mirando as an Imperial Knife Company partner, the 1941 patent application names Felix A. Mirando with that firm, and the Providence Journal identifies a same-name junior in the later company. Neither generation has been linked to the AOM3 C index entry. The comparison-only padded Army field yields no match and does not test the Navy roster.",
         "Obtain the signed naval name and suffix, date of enlistment and muster or unit. Compare the appropriate Naval personnel and muster records before attributing the patent, company role or employer.",("ftc","patent","mirando-obit","navy-musters")),
}

# These were already archival-review cases. The cards now add dated civilian
# categories, not named employers and not a completed first-OSS chronology.
EXACT = {
 13:("Thomas G Minas",2,"080942","1942-09-08","227",172,"Waiter (except private household)","unknown",
      "Request a named restaurant, business or other employer and the date of the first OSS assignment."),
 15:("Harold E Miner",2,"260743","1943-07-26","006",170,"Author, editor, or reporter","unknown",
      "Identify the publication or publisher, not an exact job from the broad code. Check the signed resume and original employer dates."),
 23:("Orin P Minnis",2,"010545","1945-05-01","118",171,"General industry clerk","unknown",
      "Request the employer and earlier assignments; the late Army entry alone cannot establish his first service or OSS appointment."),
 36:("Samuel Mirasole",1,"190942","1942-09-19","678",177,"Machine-shop or related work, not elsewhere classified","unknown",
      "Request the named civilian employer and earlier job dates; do not project his later brewery work back before the war."),
 37:("Walter J Mirbach",1,"130543","1943-05-13","105",171,"General office clerk","unknown",
      "Request the earlier office employer and appointment chronology; a broad clerical class does not identify the organization."),
 38:("Peter G Mirkine",1,"130943","1943-09-13","992",304,"Student","student",
      "Request the school and dated attendance, and compare the 10th Mountain Division assignment with the first OSS posting."),
}
EXPECTED_NEGATIVE_FIELDS={20:("exact_eight_digit",None),25:("seven_digit_zero_padded_lead","name_conflict"),
                          31:("seven_digit_zero_padded_lead",None),34:("exact_eight_digit",None),35:("seven_digit_zero_padded_lead",None)}


def validate_baseline(db, archive):
    flagged={r["source_row_number"] for r in audit_dispositions(db,limit=500,single_attempt=True)["people"]
             if r["source_page"]==PAGE and r["box_number"]==BOX}
    if flagged!=CASES.keys():
        raise ValueError("Box 528 one-log cohort changed.")
    fields={r["row"]:r for r in compare(db,archive,PAGE,PAGE,True,True)["rows"]
            if r["row"] in CASES or r["row"] in EXACT}
    if fields.keys()!=EXPECTED_NEGATIVE_FIELDS.keys()|EXACT.keys():
        raise ValueError("Eligible Box 528 protected fields changed.")
    for r,(basis,alignment) in EXPECTED_NEGATIVE_FIELDS.items():
        f=fields[r]
        if f["shared_identifier"] or f["comparison_basis"]!=basis or (
            [h["name_alignment"] for h in f["matches"]]!=([alignment] if alignment else [])
        ):
            raise ValueError(f"Field comparison changed at Box 528 row {r}.")
    for r,(_name,_attempts,entry,_date,code,*_rest) in EXACT.items():
        f=fields[r]
        hit,=f["matches"]
        if (f["comparison_basis"],f["shared_identifier"],hit["name_alignment"],hit["army_entry_date_code"],
            hit["civilian_occupation_code"],hit["private_card_context"]["layout"])!=(
                "exact_eight_digit",False,"name_agrees",entry,code,"enlistment"):
            raise ValueError(f"Check the exact Army entry for row {r}.")
    names=[r for r in db.execute("""SELECT source_row_number,last_name,first_name,middle_name_or_initial
                                     FROM source_records WHERE source_page=? AND box_number=?""",(PAGE,BOX)) if r[0] in CASES]
    with ZipFile(archive) as z,z.open(ARMY_BULK_MEMBER) as rows:
        counts,n,sha=count_candidate_prefixes(names,rows)
    if (n,sha)!=(ARMY_BULK_RECORDS,ARMY_BULK_SHA256):
        raise ValueError("Unverified Army name scan.")
    for r,c in CASES.items():
        got=counts[r]
        if (got["middle_agrees"]+got["middle_not_required"],got["middle_absent"],got["middle_differs"])!=c.counts:
            raise ValueError(f"Candidate count changed for row {r}.")


def build(db, archive, started, completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end precedes the beginning.")
    validate_baseline(db,archive)
    idx,army,tech,codes=official()
    docs=[
        dict(index_doc(idx,P,PAGE,12,BOX),locator="Printed p. 323, Box 528; selected name and rank fields visually checked"),
        dict(army,key=P+"army",locator="Pinned exact and comparison-only fields, 9,200,232 Army records; private fields withheld"),
        dict(tech,key=P+"tech",locator="PDF images 44–46, name, dates, civilian categories, standard versus reserve layout"),
        source(P+"hq",HQ,"OSS HQ & HQ DET: Personnel Lists and Card Files","Office of Strategic Services",
               "National Archives and Records Administration",None,"UD-WX1567 Box 100, surname spans on Army rolls 9 and 19 and naval officer roll 23",A),
        source(P+"timeline",TIMELINE,"Office of Strategic Services: Timeline",None,
               "National Archives and Records Administration",None,"OSS began June 1942; card date alone does not prove an earlier role",A),
        source(P+"lucidi-prewar",LUCIDI+"#page=172","Il Silurificio Italiano dal 1922 al 1945","Roberta Lucidi",
               "Società Italiana di Storia Militare","1995","Quaderno 1995, printed pp. 171–172; Minisini presidency and 1934 reorganization",C),
        source(P+"lucidi-1943",LUCIDI+"#page=194","Il Silurificio Italiano dal 1922 al 1945","Roberta Lucidi",
               "Società Italiana di Storia Militare","1995","Printed p. 194: May 26 board meeting replaced Minisini; retained as technical consultant",C),
        source(P+"navy-italy",NAVY+"#page=1","Un sottomarino di nome Sandokan","Enrico Cernuschi and Marco Sciarretta",
               "Notiziario della Marina, Italian Navy","2015-08","Opening page names Eugenio Minisini as president, Silurificio Italiano di Baia",B),
        source(P+"navy-newport",NAVY+"#page=2","Un sottomarino di nome Sandokan","Enrico Cernuschi and Marco Sciarretta",
               "Notiziario della Marina, Italian Navy","2015-08","Second PDF image: October 2, 1943 U.S.-bound departure and delegation at Newport",B),
        dict(source(P+"oss-roll",ROLLS+"#page=209","Selected OSS Documents, 1941–1945: Microfilm Roll List and Index",
               "National Archives and Records Administration","National Archives and Records Administration",None,
               "Entry 180, PDF images 208–209, Roll 114; December 1943 correspondence naming Admiral Minisini",A),
             archival_identifier="RG 226, Entry 180, Roll 114"),
        source(P+"oss-roll-late",ROLLS+"#page=219","Selected OSS Documents, 1941–1945: Microfilm Roll List and Index",
               "National Archives and Records Administration","National Archives and Records Administration",None,
               "Entry 180, image 219, naval supervision and Minisini delegation, December 1943–February 1944",A),
        source(P+"nj","https://dspace.njstatelib.org/server/api/core/bitstreams/8fe13ec2-71d9-4189-9f63-a0e2ab942d88/content#page=7",
               "Bulletin 426","New Jersey Department of Alcoholic Beverage Control","New Jersey State Library","1940",
               "Printed p. 7, same-name George Mintz retail-license holder; not the military identity",A),
        source(P+"easton","https://www.eastonpl.org/ObitPDF/1977.pdf#page=53","Obituary Index, 1977",None,
               "Easton Area Public Library",None,"Image 53, index entry John M. Minich, not John J.",B),
        source(P+"ftc","https://www.ftc.gov/system/files/documents/commission_decision_volumes/volume-4/vol4.pdf#page=360",
               "Federal Trade Commission Decisions, vol. 4","Federal Trade Commission","Federal Trade Commission",None,
               "File on Imperial Knife Company partners including Felix Mirando; no service identifiers",A),
        source(P+"patent","https://patents.google.com/patent/US2281783A/en",
               "U.S. patent 2,281,783","Felix A. Mirando","United States Patent Office (scan at Google Patents)","1942-05-05",
               "First page, Felix A. Mirando, filed March 10, 1941, assignor to Imperial Knife Company; assignment is not service evidence",A),
        source(P+"mirando-obit","https://www.legacy.com/us/obituaries/providence/name/felix-mirando-obituary?id=10028300",
               "Felix A. Mirando Jr. obituary",None,"The Providence Journal (Legacy)","2019",
               "Full name and later company role; separate junior candidate lacking a wartime link",C),
        source(P+"navy-musters","https://text-message.blogs.archives.gov/2013/12/02/know-your-records-u-s-navy-muster-rolls-and-personnel-diaries/", "U.S. Navy Muster Rolls and Personnel Diaries",
               None,"National Archives and Records Administration",None,"Research guide, not a confirmed record for Mirando",A),
        source(P+"mirasole","https://www.kunsakfh.com/obituaries/salvatoresam-mirasole","Salvatore (Sam) Mirasole obituary",
               None,"Thomas P. Kunsak Funeral Home","2018","Army service and later brewery work; no prewar employer",C),
        source(P+"mirkine","https://history.denverlibrary.org/sites/history/files/10th_mountain_index_0.pdf#page=629",
               "Members of the 10th Mountain Division",None,"Denver Public Library",None,
               "Image 629, Peter G. Mirkine, Company B, 85th Infantry; no school or OSS sequence",B),
    ]
    for n in sorted({v[5] for v in EXACT.values()}):
        docs.append(dict(codes,key=P+f"code-{n}",stable_url=codes["stable_url"]+f"#page={n}",
                         locator=f"Physical PDF image {n}; checked relevant Army civilian category visually"))
    orgs=[
        dict(key=P+"silurificio",canonical_name="Silurificio Italiano",historical_name="Silurificio Italiano",
             aliases=["Silurificio Italiano di Baia"],organization_type="industrial manufacturer",
             sector="business_and_industry",city="Baia",state_or_region="Campania",country="Italy",
             normalization_notes="Baia is the cited facility. The employer name is not substituted with its later successor or holding company."),
        dict(key=P+"newport",canonical_name="U.S. Navy Torpedo School (Newport)",
             historical_name="U.S. Navy Torpedo School",organization_type="naval school",
             sector="military",city="Newport",state_or_region="Rhode Island",country="United States",
             normalization_notes="Listed as the host for an Italian technical delegation, not as a civilian employer or evidence of a U.S. commission."),
    ]
    career=[
        result("silurificio","Silurificio Italiano","President","employment","high",B,
               "Documented from 1934 reorganization; replaced May 1943","documented_prewar",
               "Eugenio Minisini was president of Silurificio Italiano. His role is documented in the 1934 reorganization and ended when the board replaced him in May 1943.",
               "The prewar presidency is documented independently of his wartime file. The term ended during the war; the dates do not establish the immediate predecessor to OSS.",
               ("lucidi-prewar","lucidi-1943","navy-italy"),("oss-roll",),start="1934",end="1943-05",
               location=("Baia","Campania","Italy"),field="named"),
        result("silurificio","Silurificio Italiano","Technical consultant","professional_affiliation","high",C,
               "Retained in May 1943; end date and terms unknown","temporal_relation_uncertain",
               "After the May 1943 leadership change, Silurificio Italiano retained Minisini as a technical consultant.",
               "The May 1943 board change precedes the documented autumn mission to the United States. The contract, exact end date and first OSS contact or appointment are not documented, so no immediate or final employer is asserted.",
               ("lucidi-1943",),("navy-newport","oss-roll"),start="1943-05",location=("Baia","Campania","Italy")),
        result("newport","U.S. Navy Torpedo School","Leader of visiting Italian technical delegation",
               "government_assignment","medium",B,"U.S.-bound departure October 2, 1943; Newport start not pinned",
               "temporal_relation_uncertain",
               "The Italian Navy account reports Minisini departing for the United States in October 1943 and leading an Italian technical group at the U.S. Navy school in Newport.",
               "The archival roll list corroborates the wartime delegation and Navy liaison. This is an Allied assignment, not a U.S. military commission or a direct pre-OSS transfer.",
               ("navy-newport",),("oss-roll","oss-roll-late"),location=("Newport","Rhode Island","United States")),
    ]
    cases={r:(c.name,BOX,NEGATIVE,2 if r<30 else 1,c.identity,c.status,["Eugenio Minisini"] if r==22 else None,
              c.assessment,f"Box {BOX}: {c.follow}",("army",*c.refs),career if r==22 else [])
           for r,c in CASES.items()}
    for r,(name,n,_,day,code,page,label,kind,follow) in EXACT.items():
        optional=("mirasole",) if r==36 else ("mirkine",) if r==38 else ()
        notes=f"The exact nonshared Army name and protected field agree. The {day} Army entry gives the civilian category {label.lower()}; no named employer, school or first OSS date is given."
        rec=result(None,None,f"{label} (Army civilian category)",kind,"medium",A,f"Civilian category recorded on {day}",
                   "temporal_relation_uncertain",f"The name-and-reference matched Army entry records the category {label.lower()} for {name} on {day}.",
                   "This is a dated Army administrative category, not a confirmed employer or school. The relation to the first OSS assignment is unresolved.",
                   ("army",f"code-{page}"),("tech","timeline",*optional))
        cases[r]=(name,BOX,ARCHIVE,n,"high_confidence",OCCUPATION,None,notes,f"Box {BOX}: {follow}",
                  ("army","tech",f"code-{page}",*optional),[rec])
    out=assemble(db,started,completed,docs,orgs,cases,page=PAGE,prefix=P,
                 reviewer="Before OSS: Box 528 documentary and Army review")
    for s in out["sources"]:
        s["access_date"]=DATE
    for a in out["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in CASES:
            c=CASES[r]
            a.update(query_text=f"{c.name}: visually verified index, literal name band, eligible field comparison and exact or variant documentary checks.",
                     query_variant_type="single_log_disposition_manual_revisit",
                     research_notes=f"Literal Army name band: {sum(c.counts)} records, not identified people; cited documents reviewed.",
                     rejection_reasons=c.assessment)
        else:
            a["query_variant_type"]="exact_army_category_documentary_revisit"
    return out


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-zip",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    a=cli.parse_args()
    with closing(sqlite3.connect(a.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,a.army_zip,a.started,a.completed)
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
