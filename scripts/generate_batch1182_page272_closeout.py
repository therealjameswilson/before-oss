"""Save page 272 documentary histories and individual archival referrals."""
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

P = "b1182-p272-close-"
OUT = ROOT / "research/evidence-page272-closeout_batch-1182_2026-11-30.json"
REVIEWER = "Before OSS: original index, Allied service and earlier civilian work on page 272"
I, R = "needs_identity_review", "requires_archival_review"
ORDER = "https://www.ordredelaliberation.fr/fr/compagnons/paul-leistenschneider"
FINDING_AID = "https://www.ordredelaliberation.fr/sites/default/files/media/fichers/IR_CL_lettre_L_20251010.pdf#page=39"
GAZETTE = "https://www.gazzettaufficiale.it/eli/gu/1956/01/24/19/sg/pdf#page=4"
CORRIERE = "https://www.corrierealpi.it/cronaca/sulle-tracce-della-missione-tacoma-dn9tu5lg"
MONDE = "https://www.lemonde.fr/archives/article/1999/04/15/paul-leistenschneider-et-robert-noireau_3560795_1819218.html"

# Original display spelling, box, literal Army count and middle agreements (or
# ineligible), disposition, searches, resulting judgment, and box request.
HELD = {
    2: ("Charles D Leins",444,(1,0),I,"Charles D. Leins / Charles Leins; wartime service and prior work",
        "The padded field has no match; the sole literal Army name does not agree on D. Earlier work cannot be assigned by the bare name.",
        "Check the full middle name, first unit, and signed civilian employment history."),
    3: ("Louis E Leipold",444,(1,1),I,"Louis E. Leipold / Louis Leopold; exact records, military and civilian directories",
        "One literal Army name agrees on E., but the exact field did not match. Louis Leopold at page 273/31 is a separate filing with different spelling and box.",
        "Compare both signed dossiers in Boxes 444 and 446 before correcting a name, linking a roster, or transferring work."),
    4: ("Frank Leis",444,(3,0),I,"Frank Leis / Francis Leis; earlier civilian occupation and service",
        "Three literal Army names match given and family name without a printed middle to distinguish them. The short-field comparison did not corroborate a match.",
        "Find complete signed name, locality and service or hiring date to narrow the candidate workplaces."),
    5: ("Frederick J Leist",444,(1,0),I,"Frederick J. Leist / Frederick Leist; commission, military and prewar work",
        "The single literal Army name does not agree on J. A genealogy result repeating the initialized name is not evidence of a commission or employer.",
        "Verify the full J., commission and first posting, then compare signed pre-service employment."),
    7: ("Eleanor F Leiter",444,(0,0),R,"Eleanor F. Leiter / Eleanor Leiter; civilian wartime hiring and institutional sources",
        "No literal Army candidate. Collection and directory leads did not establish a first duty or dated employer for the indexed civilian. Her adjacent Leiter filing is separate.",
        "Find full F., earlier work location and the signed civilian appointment."),
    9: ("Donald M Leith",444,(2,0),I,"Donald M. Leith / Donald Leith; WWII rosters and prior occupation",
        "Neither of two literal Army names agrees on M. Bare-name genealogical returns do not identify a wartime posting or dated employer.",
        "Verify full M., locality and first duty rather than attaching another Leith history."),
    11: ("Stroyan Leith",444,(0,0),R,"Stroyan Leith / Leith, Stroyan; military service and period radio trade",
         "No literal Army candidate. The July 1943 QST lead was not independently inspectable; the indexed name and a radio advertisement do not establish salaried work or OSS timing.",
         "Check signed spelling, branches or call-sign evidence and a separate dated record of any earlier work."),
    12: ("Eva M Leitner",444,(0,0),R,"Eva M. Leitner / Eva Leitner; period institutions, archival search and CIA funds-history lead",
         "No literal Army record. The CIA document URL redirected at inspection, and other same-name professional leads did not tie the initialized person to dated pre-OSS work.",
         "Verify full M., hiring site and any dated institutional position from the signed file."),
    14: ("Elbert H Leknes",444,(0,0),I,"Elbert H. Leknes / Leknes; service and prior work, printed Leknas neighbor",
         "The short-field comparison is negative and the literal Army census yields no name match. Lloyd H. Leknas is separately printed with different given name and field.",
         "Check the full H., signed original spelling and field type. Do not transfer the neighboring driller category."),
    15: ("Ruth H Leland",444,(0,0),R,"Ruth H. Leland / Ruth Leland; WWII civilian work and institutional records",
         "No literal Army candidate. Untied directory and namesake returns did not establish her hiring chronology or a named employer.",
         "Check full H., locality and last dated position in the original hiring file."),
    16: ("M. R. Leley",444,None,I,"M. R. Leley / M R Leley / Leley; initials-only searches and civilian records",
         "Only initials are printed; the given-name Army census is inapplicable. No independent expansion of either initial or associated work was established.",
         "Read the signed name and maiden or variant forms only if documented; compare a dated registration or civilian application."),
    18: ("Camilie Lelong",444,(0,0),I,"Camilie Lelong / Camille Lelong / Lelong; French resistance, archives and period occupations",
         "The rendered index reads Camilie. No literal Army record; the later Camille Lelong obituary from the United States does not corroborate the indexed Allied record.",
         "Check signed spelling, Allied branch and nationality if documented, then verify earlier civilian work and orders."),
    19: ("Milton Lemacks",444,(1,0),R,"Milton Lemacks / Milton Lemack; short-field separated from wartime identification",
         "The padded short field retrieves a same-name Army record dated October 23, 1946, after the OSS was dissolved. Neither earlier work nor a wartime posting can be assigned from that card.",
         "Compare the unaltered signed field, first wartime posting and dated career history; keep the 1946 card as a chronology lead only."),
    20: ("Jean P Lemaitre",444,(0,0),I,"Jean P. Lemaitre / Jean Lemaître / Jean Le Maître; French personnel and resistance sources",
         "No literal Army record. Broader French historical returns did not corroborate full P., exact branch or a dated employer for this Allied index entry.",
         "Obtain signed accents and full middle name, then verify branch, first orders and a prior-work document."),
    23: ("Ubald C Lemire",444,(0,0),I,"Ubald C. Lemire / Ubald Lemire / Ubalde Lemire; US and Canadian variants",
         "No literal Army candidate and no exact-field hit. Genealogy surname returns cannot establish the printed middle information, first duty or earlier workplace.",
         "Identify signed name variant, full C. and recruiting locality; compare authorized archival service materials."),
    24: ("Robin G Lemke",444,(1,1),I,"Robin G. Lemke / Robin Lemke; military and civilian institutional work",
         "The single literal Army name agrees on G., but there is no independent dated marker or original exact-field match to warrant an occupation claim.",
         "Verify full G., locality and first posting against a separate dated earlier-work record."),
    27: ("Melville L Lemon",445,(0,0),I,"Melville L. Lemon / Melville Lemon / Lemmon; short field, wartime service and work",
         "No literal Army match and no padded-field hit. Do not adopt Lemmon or any work from nearby Lemons filings without a signed spelling.",
         "Verify the name, field type and first shift from civilian work or another assignment."),
    29: ("Carolton Lemons",445,(0,0),I,"Carolton Lemons / Carlton Lemons; variant spelling and dated earlier work",
         "The original prints Carolton. No literal Army candidate; the common spelling variant is only a query alias, and the other Lemons records have distinct names.",
         "Use the signed original spelling and locality to locate the correct record; do not transfer an adjacent occupation."),
    33: ("Roland F Lenay",445,(0,0),I,"Roland F. Lenay / Roland F. Lemay; paired names, prior work and unit records",
         "No literal Army candidate for Lenay. Lemay in Box 444 has an exact-field match of its own, not evidence for the separately printed Lenay.",
         "Lay the two signed dossiers side by side and compare independent field types, locality and work chronology."),
    34: ("George Lenen",445,(0,0),I,"George Lenen / Georges Lenen / Lenen; Allied archives and civilian work",
         "No literal Army candidate. The Allied classification alone does not identify a national branch, alternative spelling or an employer.",
         "Verify signed spelling, country and first dated posting before choosing French or other Allied records."),
    36: ("Wilma T Lenington",445,(0,0),R,"Wilma T. Lenington / Wilma Lenington; civilian directories and institutions",
         "No literal Army record. The adjacent Sidney H. Lenington filing does not corroborate this person's first appointment or earlier civilian work.",
         "Find signed T., hiring location and dated work history; do not use the nearby filing as a match."),
    38: ("Charles J Lennihan",445,(0,0),R,"Charles J. Lennihan / Charles Lennihan / Lenihan; civilian and wartime records",
         "No literal Army candidate. Newspaper, naval and institutional searches did not link a dated candidate to the indexed civilian and full J.",
         "Verify precise spelling, full J. and first civilian office; keep each Lennihan entry separate."),
    39: ("Dunning Lennihan",445,(0,0),R,"Dunning Lennihan / Dunning Lenihan; archival directories and earlier civilian work",
         "No literal Army candidate. The distinctive given name still does not independently connect a dated employer or office to the printed dossier.",
         "Check the signed hiring office, complete name and any previous-work statement."),
    40: ("Therese Lennihan",445,(0,0),R,"Therese Lennihan / Thérèse Lennihan / Therese Lenihan; civilian archives",
         "No literal Army candidate. Contemporary work and institutional leads do not establish this exact spelling or a dated employer. No family relation is assigned from the clustered names.",
         "Confirm exact signed spelling, first locality and whether the personnel file contains a dated appointment."),
    43: ("Alvin D Lennox",445,(1,1),I,"Alvin D. Lennox / Alvin Lennox; commissioned Army rosters and pre-service occupation",
         "The single literal Army name agrees on D., but the padded comparison is negative and no commissioning document ties the name-only record to the indexed officer.",
         "Compare full D., commission dates, first unit and earlier employment before accepting the Army lead."),
    44: ("Harold K Lenocker",445,(1,1),I,"Harold K. Lenocker / Harold Lenocker; commissioned Army records and civilian career",
         "The single literal Army name agrees on K.; the padded comparison is negative. Later rosters with similar names do not demonstrate the pre-OSS chronology.",
         "Verify the signed commission, complete K. and a dated earlier employer or posting."),
    46: ("Jeannette Lent",445,(0,0),R,"Jeannette Lent / Jeanette Lent; early directories, civilian appointments and archival search",
         "No literal Army candidate. Sources with similar given names and spellings lack corroboration of the indexed civilian and a dated earlier role.",
         "Find the signed name, hiring site and prior-work history; do not replace the printed given name."),
}


def validate_inputs(db,comparison,census):
    pin=ARMY_BULK_SHA256,ARMY_BULK_RECORDS
    if (comparison["payload_sha256"],comparison["source_records_scanned"])!=pin or (
        census["payload_sha256"],census["army_records_audited"],census["source_page"]
    )!=(*pin,272):
        raise ValueError("Use the pinned page 272 name census and Army comparison.")
    rows={r["row"]:r for r in comparison["rows"] if r["page"]==272}
    for r in (2,3,4,14,19,23,27,43,44):
        m=rows[r]
        expected="exact_eight_digit" if r in (3,23) else "seven_digit_zero_padded_lead"
        card=[(h["name_alignment"],h["army_entry_date_code"],h["civilian_occupation_code"])
              for h in m["matches"]]
        if (m["comparison_basis"],m["shared_identifier"],card)!=(
            expected, False, [("name_agrees","231046","499")] if r==19 else []
        ):
            raise ValueError(f"Recheck comparison at 272/{r}.")
    for group,expected in (
        ("p272-roland-f-lemay-lenay-b620",[(272,21,444),(272,33,445)]),
        ("p272-273-louis-e-leipold-leopold-b620",[(272,3,444),(273,31,446)]),
    ):
        members=db.execute("""
            SELECT s.source_page,s.source_row_number,s.box_number,l.person_id FROM source_records s
            JOIN person_source_links l USING(source_record_id) JOIN person_entities p USING(person_id)
            WHERE p.possible_duplicate_group=? ORDER BY s.source_page,s.source_row_number
        """,(group,)).fetchall()
        if [r[:3] for r in members]!=expected or len({r[3] for r in members})!=2:
            raise ValueError(f"Recheck the separate original records in {group}.")
    pending={r for (r,) in db.execute("""
        SELECT s.source_row_number FROM source_records s JOIN person_source_links l USING(source_record_id)
        JOIN person_entities p USING(person_id) WHERE s.source_page=272 AND p.research_status='not_started'
    """)}
    if pending!=set(HELD)|{6,17}:
        raise ValueError("The outstanding page 272 rows changed; recheck the release.")
    for r,c in {**{k:v[2] for k,v in HELD.items()},6:(0,0),17:(0,0)}.items():
        counts=census["counts_by_printed_row"].get(str(r))
        if (None if counts is None else (sum(counts.values()),counts.get("middle_agrees",0)))!=c:
            raise ValueError(f"Recheck literal names at 272/{r}.")


def build(db,comparison,census,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review end must follow its beginning.")
    validate_inputs(db,comparison,census)
    idx,army,*_=official()
    docs=[
        dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=272",
             archival_identifier="RG 226, Entry A1-224, Boxes 444–445",
             locator="Printed p. 272, protected fields withheld"),
        dict(idx,key=P+"index-273",stable_url=idx["stable_url"]+"#page=273",
             locator="Printed p. 273, row 31, Box 446, Louis Leopold"),
        dict(army,key=P+"army",locator="Bounded original-field comparisons and literal name census"),
        source(P+"order",ORDER,"Paul Leistenschneider: Companion of the Liberation",None,
               "Ordre de la Libération",None,
               "Biography: infantry service in 1927–1928, lawyer, mobilization, Réseau Kléber, and Free French Forces",B),
        dict(source(P+"finding",FINDING_AID,"Archives des Compagnons de la Libération: L",None,
                    "Ordre de la Libération",None,"Printed p. 38 / PDF image 39: award dossier and service booklet copy",A),
             archival_identifier="Ordre de la Libération, 1 A 600"),
        source(P+"monde",MONDE,"Paul Leistenschneider et Robert Noireau","Jacques Isnard",
               "Le Monde","1999-04-15",
               "Leistenschneider section: legal occupation, Kléber, Free French Forces, and rank of lieutenant-colonel",C),
        dict(source(P+"gazette",GAZETTE,"Gazzetta Ufficiale: Ricompense al valor militare",None,
                    "Gazzetta Ufficiale della Repubblica Italiana","1956-01-24",
                    "Issue 19, printed p. 408, PDF image 4, Medaglia d’argento, Lelli Dario",A),
             archival_identifier="G.U., 24 gennaio 1956, n. 19, p. 408"),
        source(P+"corriere",CORRIERE,"Sulle tracce della missione Tacoma",None,"Corriere delle Alpi","2008-01-05",
               "List of Allied missions; Margot-Hollis, Dario Lelli, July 1944",C),
    ]
    orgs=[
        dict(supplied_organization(db,"french-army","f61aed47-47ad-5e11-82be-3835d1bc4365","French Army"),key=P+"french-army"),
        dict(supplied_organization(db,"free-french","e69cd54a-0807-54a9-b819-01cae8268999","Free French Forces"),key=P+"free-french"),
        dict(key=P+"kleber",canonical_name="Réseau Kléber",historical_name="Réseau Kléber",
             organization_type="wartime French intelligence network",sector="federal_government",country="France",
             normalization_notes="Keep the network separate from the broader wartime Deuxième Bureau and the Free French Forces; not a civilian employer."),
        dict(key=P+"italian-navy",canonical_name="Royal Italian Navy",historical_name="Regia Marina",
             organization_type="historical armed service",sector="military",country="Italy",
             normalization_notes="The wartime Italian naval service, not the successor Marina Militare."),
    ]
    cases={}
    for r,(name,box,counts,status,queries,reason,follow) in HELD.items():
        context=("index-273",) if r==3 else ()
        cases[r]=(name,box,"not_started",0,"ambiguous" if status==I else "unresolved",status,
                  None,reason,f"Box {box}: {follow}",("army",*context) if counts is not None else context,[])
    paul=("The original Allied filing gives Paul, the distinctive truncated family name Leisten-Schnei, "
          "and lieutenant-colonel. The Order's biography gives the full spelling, and Le Monde independently "
          "gives the French Forces of the Interior rank of lieutenant-colonel in 1944. "
          "Neither source identifies an OSS transfer or an OSS employer.")
    cases[6]=("Paul Leisten-Schnei",444,"not_started",0,"high_confidence","occupation_only_found",
        ["Paul Leistenschneider"],paul,
        "Box 444: compare the signed original with Ordre de la Libération 1 A 600 to verify the form and first date of any U.S. liaison; look for an earlier law office or bar record.",
        ("finding",),[
            result(None,None,"Lawyer","unknown","high",B,
                "After military service in 1928; still practising from November 1940","documented_prewar",
                "The Ordre de la Libération describes Leistenschneider as a lawyer after his initial military service and still practising when he joined the Kléber network.",
                "The sources do not identify a firm, employment contract, private practice, or exact last day practising law.",
                ("order","monde"),location=(None,"Lorraine","France")),
            result("french-army","Infanterie","Military service in the infantry","military_assignment","high",B,
                "1927–1928; separately mobilized in 1939","documented_prewar",
                "The Order's biography reports French infantry service in 1927 and 1928.",
                "The regiment and exact dates are unstated. The 1939 mobilization is a separate event, not proof of continuous service.",
                ("order",),("finding",),start="1927",end="1928"),
            result("kleber","réseau Kléber","Intelligence service in the Kléber network","government_assignment","high",B,
                "From November 1940, before departure in 1942","documented_prewar",
                "The Order places him in the Kléber network from November 1940 while he continued working as a lawyer.",
                "This was concurrent with his documented legal occupation. The evidence does not fix the last day in the network or establish it as a paid appointment.",
                ("order","monde"),start="1940-11",location=(None,"Lorraine","France")),
            result("free-french","Forces Françaises Libres","Free French Forces service","military_assignment","medium",B,
                "Joined in London in 1943, before documented 1944 U.S. Army liaison","temporal_relation_uncertain",
                "The Order places Leistenschneider's enlistment in the Free French Forces in London in 1943.",
                "This dates his Free French service but not an OSS appointment. The later U.S. Army liaison is not evidence that he became an OSS employee.",
                ("order","monde"),("finding",),start="1943",location=("London",None,"United Kingdom")),
        ])
    dario=("The original index and the official Italian award both use Dario Lelli. The gazette places this naval "
           "radio rating in the Veneto after service in Sardinia; Corriere delle Alpi identifies the same distinctive "
           "name and radio role with OSS Margot-Hollis in the same July 1944 Veneto chronology.")
    cases[17]=("Dario Lelli",444,"not_started",0,"high_confidence","requires_archival_review",None,dario,
        "Box 444: check signed naval orders, exact attachment and transfer date, and any pre-service civilian job. Do not infer an OSS hire from mission participation.",
        (),[
            result("italian-navy","Marina","Naval radio rating who served in Sardinia","military_assignment","high",A,
                "Before his July 1944 Veneto mission; start and transfer dates unstated","documented_prewar",
                "The Italian military award identifies Lelli as a naval radio rating and places his service in Sardinia before his assignment in the Veneto.",
                "The separately documented July 1944 OSS mission anchors the sequence. No source names a ship, fixes the transfer date, or excludes an intervening assignment.",
                ("gazette","corriere"),location=(None,"Sardinia","Italy")),
        ])
    b=assemble(db,started,completed,docs,orgs,cases,prefix=P,reviewer=REVIEWER,page=272)
    for a in b["research_attempts"]:
        r=int(a["key"].rsplit("-",1)[1])
        if r in HELD:
            a.update(query_text=f"Printed p. 272/{r}: {HELD[r][4]}; original index and bounded Army review.",
                     query_variant_type="archival_research_and_disambiguation",rejection_reasons=HELD[r][5])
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
