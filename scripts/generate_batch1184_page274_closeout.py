"""Review the remaining page 274 originals without transferring other dossiers' histories."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble

P = "b1184-p274-close-"
OUT = ROOT / "research/evidence-page274-closeout_batch-1184_2026-12-01.json"
REVIEWER = "Before OSS: page 274 original names and individualized corroboration review"
I, R = "needs_identity_review", "requires_archival_review"
GOLD = "https://www.cnd-castille.org/wp-content/uploads/2021/12/Livre_dOr_CND_CASTILLE-1.pdf#page=86"
SHD = "https://www.museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/137b.pdf#page=51"
PAW = "https://www.princeton.edu/~paw/archive_new/PAW07-08/13-0514/memorials.html"
ATHENS = ("https://www.elia.org.gr/userfiles/pdf_archieve/1946%202-146%20OSS%20Base%2C%20Athens%2C%20"
          "Emmanuel%2C%20%5B6%20pgs%5D%20226-210-WN13370-6%20%28Admin%29.pdf#page=2")
CAA = "https://www.collegeart.org/pdf/caa-news-print-archive/caa-news-01-90.pdf#page=4"

# Original display name, box, literal Army candidates and agreeing middle
# information (None means ineligible), result, and specific next record needed.
HELD = {
    1: ("George H. M. Leroy",447,(5,1),I,"George H. M. Leroy / George H. M. Le Roy; commission and wartime work",
        "One of five literal Army names agrees on the first middle letter, not necessarily both printed initials. Commission and civil sources supply no separate dated marker to join a workplace.",
        "Compare the signed full middle names, commission and first station to a dated work record."),
    2: ("Phyllis L Leroy",447,(0,0),R,"Phyllis L. Leroy / Phyllis Le Roy; early civilian directories and employing offices",
        "No literal Army hit. The civilian and directory leads do not identify the full L., a dated hiring office or earlier workplace.",
        "Request a signed work declaration and verify full L., surname spacing and locality."),
    4: ("Irma E Lersch",447,(0,0),I,"Irma E. Lersch / Irma Lersch; period civilian records and historical notices",
        "No literal Army hit. A similarly named woman in a later obituary has different middle information and a birth year incompatible with adult wartime employment. Her career is not transferred.",
        "Verify the full E., civilian hiring location and signed prior-work statement."),
    5: ("James F Lesage",447,(1,0),I,"James F. Lesage / James F. Le Sage; Army, casualty references and earlier work",
        "The one literal Army name does not agree on F. WWII casualty or same-name search results lacked the independent linkage needed to adopt a posting or job.",
        "Compare full F., unit, locality and signed earlier occupation before adopting any roster entry."),
    6: ("John L Lesage",447,(1,0),I,"John L. Lesage / John L. LeSage; Army and dated earlier employment",
        "The one literal Army candidate does not agree on L. No other LeSage military lead identifies the full middle, first duty and early workplace together.",
        "Verify the full L. and original surname spacing against a second dated record."),
    7: ("Marcus J Leschin",447,(1,1),I,"Marcus J. Leschin / Marcus Jay Leschin / Mike Leschin; Princeton, 1940s sources and Army",
        "The literal Army name agrees on J. Princeton's memorial identifies Marcus Jay Leschin, Class of 1934. It does not connect the earlier class membership to the printed filing or date a pre-OSS job.",
        "Compare the signed wartime name, appointment and locality to Princeton's student record; do not use much later work as pre-OSS employment."),
    8: ("Rose M Lesher",447,(0,0),R,"Rose M. Lesher / Rose Lesher / Rose Lasher; civilian work and period newspaper sources",
        "No literal Army candidate. Lasher spelling and later same-name results do not independently match the indexed employee or identify a workplace.",
        "Find signed full M., surname spelling, hiring office and previous work."),
    9: ("Michael Lesko Jr.",447,(17,0),I,"Michael Lesko Jr. / Lesko, Michael; wartime Army service and earlier civilian work",
        "The literal name population is 17. With no middle printed, the suffix alone does not verify the service, POW or later commemoration leads for this record.",
        "Compare the signed suffix, first unit and locality with an independent dated service or employment record."),
    10: ("Wladyslaw Lesko-Sokolo",447,(0,0),I,"Wladyslaw Lesko-Sokolo / Leśko / Sokołów / Sokołowski; Polish and Allied military sources",
         "The visual index ends the surname at Sokolo. Neither the literal Army census nor the Polish variants independently establish the complete signed name and wartime branch.",
         "Recover the signed surname and whether it is truncated, then compare Polish orders and earlier occupation."),
    13: ("Ludwig P Lesser",447,(2,1),I,"Ludwig P. Lesser / Ludwig Lesser; WWII Army, German variants and earlier work",
         "One of two literal Army names agrees on P. Same-surname German and archival leads do not distinguish a full P., locality and dates; the additional digitized-folder lead was not accessible.",
         "Verify the full P. and first duty; do not transfer roles from the nearby Lesser entries."),
    14: ("Simon O Lesser",447,(0,0),I,"Simon O. Lesser / Simon Lesser; wartime civil records, literary publications and institutional archives",
         "No literal Army candidate. Later works with the complete initialized name do not establish an appointment or earlier workplace. The archival folder lead was not inspectable.",
         "Verify the intact O., start of federal duties, and dated employment records; do not date the literary career backward."),
    15: ("Virginia H Lesser",447,(0,0),R,"Virginia H. Lesser / Virginia Lesser; civilian war work and directories",
         "No literal Army result. No period source independently names the indexed civilian's work before her appointment.",
         "Obtain full H., hiring location and dated earlier employment; keep other Lesser filings separate."),
    16: ("Anne Lessinger",447,(0,0),I,"Anne Lessinger / Ann Lessinger / Marie Anne Lessinger; civilian and variant searches",
         "No literal Army hit. French variants and later historical leads do not corroborate the given name, first location or a named earlier job.",
         "Compare the signed given-name form and dated civilian work history before choosing a namesake."),
    17: ("Gilbert Lessner",447,(0,0),R,"Gilbert Lessner; earlier work, authorship and wartime institutions",
         "No literal Army candidate. The institutional finding aids name different given names; the Lessner surname alone is not a professional or personal match.",
         "Check the signed name and earliest work statement; do not assign another Lessner's career."),
    18: ("Donald Lester",447,(14,0),I,"Donald Lester; WWII service, Army register and dated early work",
         "There are fourteen literal Army candidates with no printed middle to distinguish them. Broad war returns lack a second independent identifier.",
         "Find signed complete name, locality, first duty and a separate dated identity marker."),
    19: ("Erma I Lester",447,(0,0),R,"Erma I. Lester / Erma Lester; civilian job and period work records",
         "No literal Army result. Similar surname and locality references do not name a dated prior workplace for the indexed I.",
         "Verify full I., locality and hiring paperwork; seek the signed earlier occupation."),
    21: ("Virginia S Lester",447,(0,0),R,"Virginia S. Lester / Virginia Lester; civilian agencies and period occupation",
         "No literal Army candidate. A recent professional listing cannot establish the wartime person's identity or previous work.",
         "Check full S., original appointment and prior job; preserve the different Lester names."),
    22: ("Erakley P Letcho",447,(0,0),I,"Erakley P. Letcho / Erakley Letcho; exact spelling and Slavic name variants",
         "No literal Army candidate. No independent period source connects a variant spelling with the full P., first appointment or employer.",
         "Recover the complete signed name, native-script spelling if documented, and dated first locality."),
    23: ("John Letellier",447,(0,0),I,"John Letellier / John Le Tellier; commission and contemporaneous press",
         "No literal Army candidate. The period newspaper lead cannot identify the indexed lieutenant or his earlier work without a matching assignment or other marker.",
         "Obtain complete name, dated commission, station and earlier employer before using a local notice."),
    24: ("Donald H Letendre",448,(2,1),I,"Donald H. Letendre / Donald Letendre; WWII Army and educational directories",
         "One of two literal Army names agrees on H. Much later school and obituary matches lack independent corroboration of the indexed wartime person.",
         "Compare full H., written locality and early service with a dated occupation record."),
    25: ("Lionel R Letendre",448,(1,1),I,"Lionel R. Letendre / Lionel Letendre; WWII Army, regional sources and earlier job",
         "One literal Army candidate agrees on R., but there is no independent exact field or contemporaneous work evidence for the index dossier.",
         "Verify full R., locality and first Army duty before using civilian directory leads."),
    26: ("Perry T Lethgo",448,(0,0),I,"Perry T. Lethgo / Perry Lethgo; Army captain and prewar work, short field",
         "The bounded padded-field comparison is negative and no literal Army candidate was located. A later Fort Sill or same-name military lead does not establish a dated pre-OSS assignment.",
         "Check full T., the kind of printed field, first commission and pre-service job."),
    27: ("Walter D Letner",448,(1,1),I,"Walter D. Letner / Walter Letner / Lettner; Army and prewar work",
         "The one literal name agrees on D. No independently corroborated early assignment or employer was verified. Do not change the signed spelling on a search alias.",
         "Compare full D., spelling, station and prior-work chronology."),
    28: ("George W Letson",448,(1,1),I,"George W. Letson / George Letson; Army and early local employer",
         "The one literal name agrees on W. The local and service leads do not independently tie dated employment to the original filing.",
         "Obtain full W., locality and first station with independent earlier-work evidence."),
    29: ("Margaret I Leuhrs",448,(0,0),I,"Margaret I. Leuhrs / Margaret Luehrs; civilian records and spelling variants",
         "The original prints Leuhrs. No literal Army candidate or dated civilian source independently warrants replacing it with Luehrs or assigning a workplace.",
         "Check signed full I., surname spelling and hiring locality before selecting a prior job."),
    30: ("Andrew R Levada",448,(0,0),I,"Andrew R. Levada / Andrew Levada; wartime rank notation and civilian work",
         "No literal Army candidate. The unusual original grade notation does not itself establish a branch or previous assignment, and later namesakes supply no corroboration.",
         "Read signed rank and duties in the original; compare full R. with a second dated source."),
    31: ("Regina Levander",448,(0,0),I,"Regina Levander / Rena Levander; separate original names and civilian work",
         "No literal Army result. Regina and Rena are printed separately. Similarity of names is not evidence of an alias, a particular employer or shared appointment.",
         "Compare both signed dossiers and prior-work declarations before assigning a variant."),
    32: ("Rena Levander",448,(0,0),I,"Rena Levander; wartime civilian employment, with separate Regina filing",
         "No literal Army candidate. The different given name and displayed grade must be preserved, not treated as a proof of the Regina identity.",
         "Check separately signed full name, civilian appointment, and locality or dated employment."),
    33: ("Richard C Levasseur",448,(2,0),I,"Richard C. Levasseur / Richard LeVasseur; service and civilian dates",
         "Neither of two literal Army candidates agrees on C. Modern and wartime same-name leads lack an independent association with this exact middle and work.",
         "Verify full C., first duty and separately dated prior employment."),
    34: ("Constantine Levathes",448,(0,0),I,"Constantine Levathes / Konstantinos Levathes / Gus Levathes; naval and earlier civilian records",
         "No literal Army match. The two Gus entries have different recorded grades and separate fields. The Athens ensign reference cannot establish that this original prints another name for him.",
         "Compare all three signed names, branches and chronology without making a nickname equivalence from a name alone."),
    35: ("Gus Levathes",448,(1,0),I,"Gus Levathes, PFC filing; military initials, branches and prior occupation",
         "One literal Army given-and-family match has no printed middle to distinguish it. The Athens report mentions a naval ensign, not evidence for this PFC filing.",
         "Identify full signed name, first Army unit and any separately documented change of branch."),
    37: ("Eudora L Levecki",448,(0,0),R,"Eudora L. Levecki / Eudora Levecki; civilian employer and earlier locality",
         "No literal Army name. Wartime directories and archival searches did not connect full L., a dated earlier employer and the printed civilian grade.",
         "Verify the signed name, agency start and dated work history."),
    38: ("Edgar Leveille",448,(0,0),I,"Edgar Leveille / Edgar Léveillé; US and French-language military and occupation sources",
         "No literal Army result. Canadian and French surname matches cannot corroborate the original variant or establish an earlier civilian role.",
         "Check signed accents, duty locality and date before joining a Canadian, French or US record."),
    39: ("William D Levek",448,(0,0),I,"William D. Levek / William Levek; first lieutenant and prewar work",
         "No literal Army candidate. Available source leads do not independently date the full D., commissioning and previous job.",
         "Verify written full D., signed commission, locality and earlier work documentation."),
    40: ("Adam F Levengood",448,(1,1),I,"Adam F. Levengood / Adam Levengood; precise Army field and prior employer",
         "One literal Army candidate agrees on F.; the exact field comparison is negative. Regional surname and wartime office leads lack independent corroboration.",
         "Verify full F. and field type on the commission, then check a separate dated work record."),
    41: ("Louis Levenson",448,(3,0),I,"Louis Levenson / Louis Levinson; wartime service and early jobs",
         "Three literal Army names have no printed middle to distinguish them. Other documented wartime Levenson biographies use different given names and cannot be attached here.",
         "Recover full signed name, meaning of the original grade and first duty before assigning any employment."),
    42: ("Marjorie Levenson",448,(0,0),R,"Marjorie Levenson / Marjorie Levinson; civilian work and early period institutions",
         "No literal Army candidate. Later name and institutional results cannot establish a dated workplace or the initial wartime role.",
         "Check signed variant and first employment location; keep the other Levenson dossiers separate."),
    43: ("Sara Ann Levenson",448,None,I,"Sara Ann Levenson / Sarah Ann Levinson; compound-name civilian search",
         "The printed compound given name is outside the literal Army census, not a negative result. Historical leads do not establish the original spelling and a dated civilian employer.",
         "Verify both given names, surname and hiring locality with a signed earlier-work statement."),
    44: ("Lorraine B Leverone",448,(0,0),R,"Lorraine B. Leverone / Lorraine Leverone; civilian appointment, yearbook and period sources",
         "No literal Army hit. Uninitialized student or later obituary leads do not corroborate B., the first OSS appointment, or a prior workplace.",
         "Verify full B., hiring location and a separately dated work or school record."),
    45: ("Albert R Levesque",448,(11,1),I,"Albert R. Levesque / Albert R. Lévesque; US and Canadian military and civilian sources",
         "One of eleven literal Army names agrees on R. The broader surname cohort and variants offer no independently confirmed first duty or earlier employment.",
         "Verify full R., signed accents and two distinguishing identity markers."),
    46: ("George Levetine",448,(0,0),I,"George Levetine / George Levitine; original cross-page pair and academic and military sources",
         "The separately printed George Levitine at p. 275/18 uses the spelling in the art-history biography and has a grade and field this original lacks. No independent record links the two original filings.",
         "Compare the signed files in Boxes 448 and 449. Do not transfer Levitine's school or two military branches to this spelling without confirmation."),
}


def validate(db,comparison,census):
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,274):
        raise ValueError("Recheck the pinned page 274 comparison and name census.")
    exact={"exact_eight_digit","seven_digit_zero_padded_lead"}
    observed={(r["row"],r["comparison_basis"],r["shared_identifier"],len(r["matches"]))
              for r in comparison["rows"] if r["page"]==274 and r["comparison_basis"] in exact}
    if observed!={(12,"exact_eight_digit",False,0),(26,"seven_digit_zero_padded_lead",False,0),
                  (40,"exact_eight_digit",False,0)}:
        raise ValueError("Recheck which protected-field comparisons actually returned candidates.")
    for g,want in (
        ("p274-edmond-lesout-b620",[(274,11,447),(274,12,447)]),
        ("p274-regina-rena-levander-b620",[(274,31,448),(274,32,448)]),
        ("p274-gus-levathes-b620",[(274,35,448),(274,36,448)]),
        ("p274-275-george-levetine-levitine-b620",[(274,46,448),(275,18,449)]),
    ):
        members=db.execute("""
            SELECT s.source_page,s.source_row_number,s.box_number,l.person_id
            FROM source_records s JOIN person_source_links l USING(source_record_id)
            JOIN person_entities p USING(person_id) WHERE p.possible_duplicate_group=?
            ORDER BY s.source_page,s.source_row_number
        """,(g,)).fetchall()
        if [r[:3] for r in members]!=want or len({r[3] for r in members})!=2:
            raise ValueError(f"The original filings changed in {g}.")
    outstanding={r for r, in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=274 AND p.research_status='not_started'
    """)}
    if outstanding!=set(HELD)|{3,36}:
        raise ValueError("Recheck which page 274 people are still unreviewed.")
    for r,count in {**{k:v[2] for k,v in HELD.items()},3:(0,0),36:(1,0)}.items():
        v=census["counts_by_printed_row"].get(str(r))
        got=None if v is None else (sum(v.values()),v.get("middle_agrees",0))
        if got!=count:
            raise ValueError(f"Recheck literal-name data for 274/{r}.")


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate(db,comparison,census)
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=274",
             archival_identifier="RG 226, Entry A1-224, Boxes 447–448",locator="Printed p. 274; protected fields withheld"),
        dict(idx,key=P+"index-275",stable_url=idx["stable_url"]+"#page=275",
             locator="Printed p. 275, row 18, Box 449: George Levitine"),
        dict(army,key=P+"army",locator="Page 274 literal-name census and three negative bounded field comparisons"),
        source(P+"gold",GOLD,"Livre d’Or CND–Castille",None,"CND–Castille",None,
               "PDF image 86; Jacques Leroyer, December 1941",B),
        dict(source(P+"shd",SHD,"Dossiers individuels: Service historique de la Défense inventory",None,
                    "Service historique de la Défense / Musée de la Résistance en ligne",None,
                    "PDF image 51; individual dossier of Jacques Leroyer, 1943–1955",A),
             archival_identifier="GR 28 P 4 36–219; related GR 16 P 366568"),
        source(P+"princeton",PAW,"Memorials: Marcus Jay Leschin ’34",None,"Princeton Alumni Weekly",
               "2008-05-14","Class of 1934 entry; names Marcus Jay Leschin and does not establish a pre-OSS workplace",B),
        source(P+"athens",ATHENS,"Athens Mission: administrative report",None,
               "Hellenic Literary and Historical Archive",None,
               "PDF image 2, section IV: Ensign Levathes, January 1946; no previous employer given",A),
        source(P+"caa",CAA,"George Levitine, 1916–1989","Doug Farquhar","CAA News / College Art Association",
               "1990-01","January–February issue, pp. 7–8: education and military career of the differently indexed George Levitine",B),
    ]
    orgs=[dict(key=P+"cnd",canonical_name="Confrérie Notre-Dame (CND–Castille)",
               historical_name="Confrérie Notre-Dame",organization_type="French resistance network",
               sector="unknown",country="France",
               normalization_notes="The published Livre d’Or uses CND–Castille for the network's history. A roster entry is not proof of pay or a government appointment.")]
    cases={}
    for row,(name,box,counts,status,queries,reason,follow) in HELD.items():
        other={7:("princeton",),34:("athens",),35:("athens",),46:("index-275","caa")}.get(row,())
        identity="probable" if row==7 else "ambiguous" if status==I else "unresolved"
        cases[row]=(name,box,"not_started",0,identity,status,None,reason,f"Box {box}: {follow}",
                    (("army",) if counts is not None else ())+other,[])
    jacques=("The printed Allied entry is Jaques Leroyer. The Livre d’Or and the French military inventory agree on "
             "Jacques Leroyer, a distinctive near-spelling, with French resistance context. Neither source gives the "
             "signed name, confirms the grade in the index or shows an OSS transfer.")
    cases[3]=("Jaques Leroyer",447,"not_started",0,"probable",I,None,jacques,
        "Box 447: verify signed name and rank against GR 28 P 4 36–219 and find the first OSS contact or posting.",
        ("army","shd"),[
            result("cnd","CND–Castille","Resistance network member (possible identity)","professional_affiliation",
                   "medium",B,"Listed under December 1941; length of affiliation and OSS interval unstated","documented_prewar",
                   "The CND–Castille association's Livre d’Or lists Jacques Leroyer under December 1941.",
                   "The French inventory names a dossier for Jacques. The near-spelling does not establish the OSS identity, payment, or a last assignment.",
                   ("gold",),("shd",),location=(None,None,"France")),
        ])
    cases[36]=("Gus Levathes",448,"not_started",0,"probable",R,None,
        "The Athens report names Ensign Levathes and the original records Gus with an ensign grade. The report does not give a first name, a prior job or the date of any earlier transfer; its January 1946 entry is after OSS was disbanded.",
        "Box 448: seek the signed ensign's Navy orders and any earlier employer; do not attach this report to the separately indexed Army private or Constantine.",
        ("army","athens"),[])
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=274)
    for source_record in b["sources"]:
        source_record["access_date"]="2026-12-01"
    url={s["key"][len(P):]:s["stable_url"] for s in docs}
    for a in b["research_attempts"]:
        row=int(a["key"].rsplit("-",1)[1])
        if row in HELD:
            a.update(query_text=f"Printed p. 274/{row}: {HELD[row][4]}; original index and applicable bounded Army check.",
                     query_variant_type="archival_research_and_disambiguation",rejection_reasons=HELD[row][5])
        if row in (3,7,34,35,36,46):
            refs={3:("gold","shd"),7:("princeton",),34:("athens",),35:("athens",),
                  36:("athens",),46:("index-275","caa")}[row]
            a["research_notes"]+=" Reviewed context: "+"; ".join(url[k] for k in refs)+"."
        if row==36:
            a["rejection_reasons"]="A later administrative mention with grade but no given name supplies no dated pre-OSS work."
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for option in ("database","comparison","name-census"):
        parser.add_argument("--"+option,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        b=build(db,json.loads(args.comparison.read_text()),json.loads(args.name_census.read_text()),
                args.started,args.completed)
    EvidenceBundle.model_validate(b)
    OUT.write_text(json.dumps(b,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
