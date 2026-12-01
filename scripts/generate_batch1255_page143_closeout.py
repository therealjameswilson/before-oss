"""Record the last first inspections on printed p. 143 with qualified chronology."""
import argparse
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_RECORDS, ARMY_BULK_SHA256
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1160_page250_documentary import supplied_organization
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.list_source_inspection_gaps import select_gaps


PAGE, DATE, P = 143, "2026-12-01", "b1255-p143-close-"
REVIEWER = "Before OSS: page 143, Felip’s French file and Fenner’s bookkeeping"
OUT = ROOT / "research/evidence-page143-closeout_batch-1255_2026-12-01.json"
I, R, W, F, T = "needs_identity_review", "requires_archival_review", "in_progress", "candidate_found", "needs_temporal_review"
ROSTER = "https://digitalcollections.hoover.org/internal/media/dispatcher/331574/full#page=7"
DIRECTORY = "https://www.digifind-it.com/maplewood/data/city-directories/1942/1942_p5.pdf#page=41"
SHD_NET = ("https://www.servicehistorique.sga.defense.gouv.fr/sites/default/files/2019-10/"
           "SHDGR_INV_28P4_DOSSIERS_DES_AGENTS_DES_RESEAUX_0.pdf#page=354")
SHD_16 = "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/SHDGR_16P_F.pdf"
PRESS = {7:1,32:1,33:1,42:5,45:5,46:5}

# Indexed name and filing, outcome, Army name-census counts, disposition and next step.
HOLDS = {
    1:("Louis Feldman",231,I,31,0,
       "Thirty-one literal Army names, with no middle identifier in the index. The exploratory padded field did not match. No dated commission picks a card for the Lieutenant filing.",
       "Confirm the complete Army appointment and field type alongside early locality before checking the corresponding employer.",()),
    2:("Margaret Feldman",231,R,0,0,
       "No literal Army name or inspectable career crosswalk for this ungraded source row. Adjacent Feldman entries do not supply her identifiers.",
       "Compare the signed full name and earliest office or grade. Then check dated workplace or directory entries independently.",()),
    3:("Morris Feldman",231,I,32,0,
       "Thirty-two literal Army records compete for the unnumbered Private filing. A private grade, without another identifier, does not select one of their civilian histories.",
       "Verify the complete name, dated unit and independent locality before rechecking the Army cards.",()),
    7:("Samuel R Feller",231,F,0,0,
       "No literal Army name. The 1940 newspaper pointer has not been verified at article level and does not establish the indexed R. or an employer.",
       "Recover signed R. and earliest location before checking the June 1940 newspaper and local employer records.",()),
    9:("Robert J Fellner",231,R,0,0,
       "No literal Army name. Similar names in wartime sources do not tie the full indexed spelling and J. to a dated earlier position.",
       "Verify signed J., surname and posting, then compare a contemporary directory of the relevant locality.",()),
    10:("Jane Y Fellows",231,R,0,0,
        "No literal Army card. No inspected service or employer document identifies this Y.; the neighboring Fellows filing is separate.",
        "Confirm signed full Y., dated office and first appointment, then check the appropriate locality’s institutional records.",()),
    11:("Lillian W Fellows",231,R,0,0,
        "No literal Army card. A shared surname with Jane Y. does not establish an identity, employer, or workplace.",
        "Confirm signed full W. and earliest role and locality before comparing records under any longer name.",()),
    17:("Arthur P Felton II",231,I,5,1,
        "The August 1941 private card agrees on Arthur P. and an ordinal suffix, but the exploratory padded field did not match the later warrant-grade filing; four other literal Army names are not P. The same-name genealogy reference documents no warrant appointment. No work category is assigned without the service crosswalk.",
        "Obtain the signed warrant appointment and previous-service card reference. Compare prior locality and the civilian code before attaching a photographer’s occupation.",()),
    18:("Marjorie Nellie Felton",231,R,0,0,
        "No literal Army result for the compound given names. No dated institutional or employer record securely identifies this person; the neighboring Arthur filing supplies no identity linkage.",
        "Verify complete signed name, first posting and earlier place before searching period workplaces.",()),
    19:("Robert Henry Fendick",231,R,0,0,
        "No literal Army result for both given names. The historical Fendick surname results inspected for discovery do not identify this wartime filing.",
        "Check signed full name and first assignment; compare dated occupation records only after establishing locality.",()),
    20:("Emile M Fendler",231,R,0,0,
        "No literal Army name and no verified earlier post for the indexed M. Similar spellings have not been established as aliases.",
        "Verify the signed spelling and first assignment, then search period directories or branch records.",()),
    21:("Joseph C Fenelly",231,I,0,0,
        "No literal Army match. The navy-style Lieutenant Commander grade directs the search to naval records, but no inspected commission identifies this C. or licenses expansion to Fennelly.",
        "Compare the original naval commission, branch and signed surname before searching earlier navy or civilian directories.",()),
    23:("Roger Fenies",231,I,0,0,
        "The French Resistance register indexes an Aurillac-born Roger Jean Baptiste Alain Feniès. The OSS filing gives French Sergeant but no comparable birth information, unit or second given name. No work or service chronology is assigned from the possible match.",
        "Compare Box 231’s signed names and Sergeant posting with SHD GR 16 P 220405; use the French dossier only if the identities can be tied independently.",("fenies-shd",)),
    27:("Marian J Fennemore",231,R,0,0,
        "No literal Army result. A Marian in a museum accession context does not identify this indexed J. or a dated wartime employment relationship.",
        "Check signed full J., service location and any documented surname variants before distinguishing period candidates.",()),
    29:("John S Fenseca",231,R,0,0,
        "No literal Army result. Fonseca and similar spellings are search variants only; no inspected dated record verifies an alias or earlier role.",
        "Confirm the signed name and first dated assignment before reopening any spelling variant.",()),
    30:("Cordelia Franc Fenton",231,R,0,0,
        "No literal Army result. The printed Franc is not expanded to Frances. Earlier same-surname mentions do not establish her employment or identify the indexed person.",
        "Check the full signature, date and type of appointment; search dated directories under attested spellings only.",()),
    31:("Ernest Fenton",231,I,3,0,
        "No exact eight-digit Army result; three different literal cards, including two with additional initials, do not identify this unqualified Ernest. The British naval namesake lead does not match the indexed context.",
        "Verify the original protected field and signed names, with dates and locality before rechecking Army records.",()),
    32:("Joseph G Fenton",232,F,15,0,
        "Fifteen literal Army records, none agreeing on G. The March 1940 press pointer has not established a second identifier or employer.",
        "Verify signed G. and earliest duty, and then compare the saved press issue with dated geographic or employment information.",()),
    33:("Mary E Fenton",232,F,1,1,
        "The single name card agrees on E. and gives an April 1944 private entry without a comparable eight-digit field. Neither the OSS filing nor the saved 1957 press pointer confirms that wartime identity.",
        "Compare signed E., earliest duty and distinct locality before adopting the card or relying on later newspaper context.",()),
    42:("Charles G Ferguson",232,F,156,4,
        "The exact Army field did not match; four of 156 literal first-and-family names give G., with distinct times and categories. Press pointers are not corroborating identifiers until individually inspected.",
        "Use the signed G., verified field type and an independent locality or unit before attributing an Army or press occupation.",()),
    45:("James Ferguson",232,F,317,0,
        "Three hundred seventeen literal Army records compete for the unnumbered, no-middle filing. Neither newspaper pointers nor the adjacent C. and J. filings identify one of them.",
        "Obtain signed full names, locality and earliest assignment; compare the separately indexed James C. and James J. dossiers without merging.",()),
    46:("James J Ferguson",232,F,317,5,
        "One exploratory padded value retrieves a February 1942 Army card agreeing on the name, but five literal J. records exist. The residual category is nonspecific and the padded value is not an exact identifier match.",
        "Verify field type, full J. and independent dated locality or unit. Keep the C. and unqualified James filings separate; inspect relevant press leads only afterward.",()),
}


def documents():
    index,army,tech,codes=official()
    docs=[dict(index,key=P+"index",stable_url=index["stable_url"]+"#page=143",
               archival_identifier="RG 226, Entry A1-224, Boxes 231–232",locator="Printed p. 143; protected fields omitted"),
          dict(army,key=P+"army",locator="Literal names, exact and exploratory padded fields; Fenner card has Essex County, New Jersey and September 1942 entry"),
          dict(tech,key=P+"tech",locator="Army enlisted-card layout and state/county fields; officer transitions and missing records are not resolved by this dataset"),
          dict(codes,key=P+"codes",locator="Physical image 170, category 0-01; Code 72, New Jersey, Essex County")]
    for key,url,title,author,publisher,date,locator,quality,identifier in (
        ("felip-net",SHD_NET,"Dossiers individuels des agents des réseaux et des mouvements",
         "Service historique de la Défense","Service historique de la Défense, Vincennes","2017",
         "P. 353: GR 28 P 4 392 à 396, Réseaux rattachés à l’OSS; p. 354: Jean-Marie Felip personal dossier, cross-reference GR 16 P 220062",
         A,"GR 28 P 4 393 / 53"),
        ("felip-16",SHD_16+"#page=126","Titres, homologations et services pour faits de résistance: F",
         "Service historique de la Défense","Service historique de la Défense; Musée de la Résistance en ligne",None,
         "Image 126: Jean Marie Felip, Prades; homologation entries do not date an earlier assignment",A,"GR 16 P 220062"),
        ("fenies-shd",SHD_16+"#page=132","Titres, homologations et services pour faits de résistance: F",
         "Service historique de la Défense","Service historique de la Défense; Musée de la Résistance en ligne",None,
         "Image 132: Roger Jean Baptiste Alain Fenies, Aurillac; does not identify the NARA Sergeant",A,"GR 16 P 220405"),
        ("fenner-oss",ROSTER,"Index of Personnel Interviewed in the North African Theater of Operations",
         "Office of Strategic Services","Hoover Institution Library & Archives",None,
         "Image 7, entry 181: Ronslow P. Fenner, First Lieutenant, Algiers; interview reference p. 36, section VI",A,"HIA-GOODFELLOW-4-A-9-10-7"),
        ("fenner-directory",DIRECTORY,"Oranges Directory, 1942","Price & Lee Co.",
         "Price & Lee Co.; Maplewood directory collection","1942",
         "Printed p. 259, right column, Fenner group: Ronslow as a bookkeeper working in New York; firm unspecified",C,None),
    ):
        docs.append(dict(source(P+key,url,title,author,publisher,date,locator,quality),archival_identifier=identifier))
    return docs


def build(db,compare,census,context,started,completed):
    pin=(ARMY_BULK_SHA256,ARMY_BULK_RECORDS)
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started) or (
        compare["payload_sha256"],compare["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"])!=(*pin,PAGE) or (
        context["payload_sha256"],context["army_records_audited"])!=pin:
        raise ValueError("Recheck timestamps and Army archive provenance.")
    pending=select_gaps(db,page=PAGE,limit=46)
    chosen=HOLDS.keys()|{5,28}
    if pending["people_matching"]!=24 or chosen!={p["row_in_page"] for p in pending["people"]}:
        raise ValueError("Recheck the exact 24 remaining first-inspection gaps.")
    counts=census["counts_by_printed_row"]
    for r,(_,_,_,count,middle,*_) in HOLDS.items():
        obs=counts[str(r)]
        if (sum(obs.values()),obs.get("middle_agrees",0))!=(count,middle):
            raise ValueError(f"Recheck Army names at {PAGE}/{r}.")
    groups=context["matches_by_printed_row"]
    if counts["5"] or counts["28"]!={"middle_agrees":1} or {int(k) for k in groups}!={1,3,17,28,31,32,33,42,45,46} or any(
        len(v)!=sum(counts[k].values()) for k,v in groups.items()) or groups["45"]!=groups["46"]:
        raise ValueError("Recheck inspected groups and shared Ferguson names.")
    fenner,=groups["28"]
    signature=("FENNER RONSLOW P","230942","001","PVT","enlistment",["22","013"])
    if tuple(fenner[k] for k in ("name","entry_date_code","occupation_code","grade","layout","residence_codes"))!=signature:
        raise ValueError("Recheck Fenner’s Army context.")
    checked={x["row"]:(x["comparison_basis"],len(x["matches"])) for x in compare["rows"] if x["row"] in chosen}
    if checked!=({r:("exact_eight_digit",0) for r in (31,42)} |
                 {r:("seven_digit_zero_padded_lead",0) for r in (1,17,28)} |
                 {46:("seven_digit_zero_padded_lead",1)}):
        raise ValueError("Recheck exact and exploratory results.")
    padded,=next(x["matches"] for x in compare["rows"] if x["row"]==46)
    if (padded["army_entry_date_code"],padded["civilian_occupation_code"],padded["name_alignment"])!=("050242","999","name_agrees"):
        raise ValueError("Recheck the non-exact James J. lead.")
    presses=dict(db.execute("""SELECT s.source_row_number,COUNT(*) FROM candidate_matches c
        JOIN person_source_links USING(person_id) JOIN source_records s USING(source_record_id)
        WHERE source_page=143 AND source_row_number IN (7,32,33,42,45,46)
        AND candidate_type='source' AND match_assessment='unreviewed' GROUP BY 1"""))
    if presses!=PRESS:
        raise ValueError("Recheck the saved uninspected press leads.")
    separated=db.execute("""SELECT COUNT(DISTINCT person_id) FROM person_source_links JOIN source_records USING(source_record_id)
          WHERE source_page=143 AND source_row_number IN (44,45,46)""").fetchone()[0]
    if separated!=3:
        raise ValueError("Do not collapse the three James Ferguson originals.")
    cases={r:(name,box,F if r in PRESS else W,1,"ambiguous" if s in (F,I) else "unresolved",s,None,
              note,f"Box {box}: {follow}",("army","tech",*ctx),[])
           for r,(name,box,s,_,_,note,follow,ctx) in HOLDS.items()}
    cases[5]=("Jean Marie Felip",231,W,1,"high_confidence",T,["Jean-Marie Felip"],
        "The same distinctive full name appears in the NARA index and the French military archive subdivision explicitly for OSS-attached networks. The archive directly cross-references the French Resistance homologation dossier. This identifies the French counterpart without converting the dates of its papers into service dates.",
        "Box 231 and SHD GR 28 P 4 393 / 53 and GR 16 P 220062: compare first dated unit and occupation statements to establish whether any Resistance or civilian role preceded OSS.",
        ("army","felip-net","felip-16"),[])
    cases[28]=("Ronslow P Fenner",231,W,1,"high_confidence",T,None,
        "The OSS interview index agrees exactly on the distinctive Ronslow P. name and shows First Lieutenant at Algiers; NARA prints Captain. The single Army literal name gives the same P.; the residence code is Essex County, which agrees with the contemporary directory’s East Orange locality, and the accounting category corroborates the general line of work. The exploratory padded field did not match. No date of promotion or common service number is inferred.",
        "Box 231: use the original signed commission, Algiers interview p. 36 section VI, and entry papers to establish the first OSS role and whether the 1942 civilian job immediately preceded service; identify any named firm.",
        ("army","tech","codes","fenner-oss","fenner-directory"),[
            result(None,None,"Bookkeeper","employment","medium",C,
                   "Reported in the 1942 directory; exact employment and OSS dates unknown","temporal_relation_uncertain",
                   "The 1942 Oranges Directory lists Ronslow Fenner as a bookkeeper working in New York; it does not name his employer.",
                   "Bookkeeper is the directory’s role. The September Army card uses the broader accountants and auditors category. Neither source proves the last civilian job or the order relative to the first OSS appointment.",
                   ("fenner-directory",),("army","codes","fenner-oss"),location=(None,"New York","United States"),field="unnamed"),
            result("army-us","United States Army","Private at Army entry","military_assignment","medium",A,
                   "Army entry dated September 23, 1942; OSS accession and promotions not dated","temporal_relation_uncertain",
                   "The Army enlistment archive records Ronslow P. Fenner entering as a private in September 1942.",
                   "The Algiers interview index records a later-appearing commissioned grade but does not date his OSS accession. The enlisted-to-officer paperwork was not examined and no immediate military predecessor is asserted.",
                   ("army",),("tech","fenner-directory","fenner-oss"),location=(None,None,"United States")),
        ])
    orgs=[dict(supplied_organization(db,"army-us","28a26f92-78af-5a1a-9c09-a843eb5975b4","United States Army"),key=P+"army-us")]
    b=assemble(db,started,completed,documents(),orgs,cases,prefix=P,reviewer=REVIEWER,page=PAGE)
    for entry in b["sources"]:
        entry["access_date"]=DATE
    for attempt in b["research_attempts"]:
        r=int(attempt["key"].rsplit("-",1)[1])
        attempt["query_text"]=cases[r][0]+": official OSS index and pinned Army exact/padded or literal name search; reviewed supplementary sources where cited."
        if r in HOLDS:
            attempt["rejection_reasons"]=HOLDS[r][5]
        if r in PRESS:
            attempt["research_notes"]+=" Saved newspaper pointers were not counted as inspected."
    if (len(b["research_attempts"]),len(b["claims"]))!=(24,2):
        raise ValueError("Recheck inspection and citation totals.")
    return b


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    for flag in ("database","comparison","name-census","context"):
        cli.add_argument("--"+flag,type=Path,required=True)
    for flag in ("started","completed"):
        cli.add_argument("--"+flag,required=True)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                json.loads(args.context.read_text()),args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
