"""Document Box 796's editorial careers and education without inferring unrecorded transfers."""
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
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, load_old
from scripts.generate_batch1464_box728_closeout import prior_item
from scripts.generate_batch1524_box788_closeout import AMB, DONE, F, coded, row
from scripts.verify_documentary_army_cohort import PrintedRow, verify_cohort

BOX, LOCATION, DATE, P = 796, "230/86/42/04", "2026-12-07", "b1532-box796-"
OUT = ROOT / f"research/evidence-box796-closeout_batch-1532_{DATE}.json"
OLD = ("evidence-page478-sylvester-vacek-to-florencio-valenzuela-review_batch-976_2026-10-30.json",
       "evidence-page479-melchiore-valeriano-to-william-van-cleef-review_batch-977_2026-10-30.json")
V = "verified_employer_found"
VACIRCA = ("The indexed forename remains Vincenzon. Periodical records, scholarship and the specific wartime collaborator "
           "context support Vincenzo Vacirca. The publication credit verifies La Strada in 1937; the consular-history study "
           "distinguishes editing Il Nuovo Mondo from later compensated contributions. A 1942 VOA staff account does not "
           "supply a departure day or establish a direct OSS transfer.")
VAIKS = ("The protected December 1942 Army card has a partial surname and a suffix, not the literal indexed spelling. "
         "The distinctive name fragment and birth-year context support the artist identified by two sources; the date differs "
         "from the earlier October transcription. Institutional sources establish art-school graduation, not a civilian employer. "
         "The reported advertising-agency work was postwar.")
VAIVADA = ("The 1940 periodical identifies him as Naujienos city editor. An April 1942 contemporary article reports that "
           "he left Lithuanian American Week's staff for the War Department. It does not establish the title, hiring authority "
           "or later OSS sequence. The separate 1935 archive lists a flight-association secretary, not necessarily staff employment.")
VALLIERES = ("The protected reserve card agrees on the name and codes student status. The 1940 Merrimac school report "
             "gives Armand I Vallieres and the American University scholarship. A later chapter register agrees on the exact "
             "initial and 1941 initiation. The contemporary chapter notice uses J; the discrepancy is retained and no degree "
             "or exact university enrollment end date is asserted.")
VALLIMARESCU = ("The uncommon name, Army rank context, scholarly service header and first-person oral history support the "
                "same Harvard graduate and wartime Army/OSS participant. The padded comparison missed. The 1942 biographical "
                "graduation year is retained as reported; the recollection includes a broader Harvard period. Exact earlier "
                "posting and OSS entry are not dated. The translation job concerning oil litigation was after discharge.")
VAI = ("The published Cambridge caption maps the indexed spelling to Wichian Waiwanon and documents Free Thai officer status "
       "in 1944. It does not name a civilian employer, date the start of Free Thai duty, or establish an OSS transfer.")
VALAKIS = ("Franklin Pierce's newspaper identifies wartime OSS work and later teaching, but does not date the individual "
           "academic appointments before OSS. The postwar Boston directory does not supply earlier work.")

ROWS = {
    (478,23):row("Robert Vacasovich","Variant spelling and civil namesakes do not independently tie a prewar job to the filing.","Find a signed full name and independently dated work history."),
    (478,24):row("Sylvester Vacek","Multiple namesakes lack the second identity corroborator or a dated earlier-work bridge to the filing.","Check the original protected field type and signed work history."),
    (478,25):row("Vincenzon Vacirca",VACIRCA,"Seek the individual 1942 OWI payroll and initial OSS appointment; preserve the index spelling.",prior=H,old=V),
    (478,26):row("Charoen Vadhanapanic","Thai/romanized spelling searches did not identify an independent earlier role. Do not infer Free Thai membership or education from related names.","Confirm Thai-script name and an individual service or recruitment record."),
    (478,27):row("Anthony Vaiksnoras",VAIKS,"Check the signed card spelling and earlier art-school and work records; do not attach the postwar advertising employer.",prior=H,old=OCC,status=DONE),
    (478,28):row("Margaret B Vaill","The postwar claims namesake lacks the middle initial and a wartime link. It does not substantiate earlier employment.","Find the full middle name, an original appointment and prior occupation."),
    (478,29):row("Anthony S Vaivada",VAIVADA,"Find the original Week staff notice, specific War Department appointment and first OSS association.",prior=H,old=V),
    (478,30):row("Vichien Vaivananda",VAI,"Locate a contemporary Thai-language record of earlier work and the individual assignment date.",prior=H),
    (478,31):row("Sotirios G Vakakas","The declassified roster and memorial agree on his wartime rank and OSS group. The Army comparison missed; the general unit history does not establish his earlier posting or civilian work.","Recover a signed pre-OSS assignment and prior occupation.",prior=F),
    (478,32):row("Apollon P Valakis",VALAKIS,"Seek individually dated teaching appointments and wartime recruitment files.",prior=H),
    (478,33):coded("Filippo A Valastro","The protected October 1940 card supplies the actors/actresses category, not a theater, company, engagement or dates of work.","Find a dated performance or payroll record that independently matches the filing."),
    (478,34):row("Stanley Valcik","The literal Army lead and the later same-name military references do not independently link the unnumbered filing to earlier employment.","Find signed identity, service and dated occupation corroborators.",prior=AMB,status=ID),
    (478,35):row("Jean P Valdene","The proposed Free French namesake has a fuller surname. There is no signed link to this initialized filing or earlier role.","Confirm literal and variant names using a signed record before assigning French service or employment.",prior=AMB,status=ID),
    (478,36):row("Carlos Valensuela","Valenzuela is a search variant, not a correction. Similar names do not establish the identity or an earlier occupation.","Find signed name, two corroborators and a relevant work date."),
    (478,37):row("Louis Valenti","Three distinct Army name leads cannot be attached to the unnumbered OSS filing. They provide no single verified prior employer.","Require two corroborating identifiers and a signed earlier-work record.",status=ID),
    (478,38):row("Pasquale T Valenti","The printed field was not eligible for this Army comparison. Other Pasquale or Louis Valenti biographies are not linked work evidence.","Check the field type, signed name and any earlier job."),
    (478,39):row("RJM V Valentin","The initials-only entry and clipped possibly note do not establish an expanded name, nationality or earlier employer.","Preserve the literal note and seek a signature to resolve it.",prior=AMB,status=ID),
    (478,40):row("Bruce M Valentine","The exact Army comparison missed. Other Valentine names cannot establish an earlier role for Bruce.","Look for two independent identifiers and signed prior employment.",status=ID),
    (478,41):row("John Valentine","Eight literal Army leads do not establish an identity. No dated earlier employer can be assigned from a common name alone.","Require two independent identity corroborators before evaluating any prior job.",status=ID),
    (478,42):row("Samuel B Valentine","No independent archival or institutional record gives a dated employer for the precise initialized name.","Check signed identity, wartime appointment and prior work."),
    (478,43):row("Bruno J Valentini","The exact comparison missed. Valentino, Valentini and Valentine results are not interchangeable.","Confirm protected field type, signed name and earlier work.",status=ID),
    (478,44):coded("Charles B Valentino","The protected October 1942 intake supplies a general construction category, not a contractor or dated project.","Locate the signed workplace and first assignment."),
    (478,45):coded("Matthew A Valenza","The protected December 1942 intake gives a construction category. It does not establish a named firm or a project chronology.","Locate the signed workplace and date of Army/OSS transition."),
    (478,46):coded("Florencio A Valenzuela","The January 1943 intake records student status only. Other surname variants and later service references do not name an earlier school.","Seek enrollment evidence and the first assignment order."),
    (479,1):row("Melchiore Valeriano","No independently identified earlier role results from the literal Melchiore or related variants.","Verify signed name and wartime chronology; do not expand the given name conjecturally."),
    (479,2):row("Helen Valerius","No separately corroborated earlier work links to the unnumbered filing. Later civic and same-surname results remain namesakes.","Find signed identity and previous occupation or appointment."),
    (479,3):coded("Neal A Valiant","The September 1943 protected card records a general transport category, not a named company, route or employment period.","Find a signed employer statement and first OSS appointment."),
    (479,4):row("Edgar M Valk","The zero-padded field comparison missed. No earlier position can be linked through the initial alone.","Check the original field type and exact earlier-work record.",status=ID),
    (479,5):row("Dale E Vallance","No independently matched wartime or dated commercial antecedent supports a prior job.","Find signed name, wartime assignment and pre-service work."),
    (479,6):row("Jean Vallery","Similar Vallery/Valléry/Valery names are discovery leads and do not identify this unnumbered filing or a role.","Find explicit spelling and documentary work or service chronology."),
    (479,7):row("Armand I Vallieres",VALLIERES,"Locate university enrollment and active duty records; preserve the chapter's initial variant without treating it as a correction.",prior=H,old=OCC,status=DONE),
    (479,8):row("Serban Vallimarescu",VALLIMARESCU,"Seek actual Army and OSS posting orders, a dated academic record, and any pre-service employer; preserve the clipped note.",prior=H,old=OCC,status=DONE),
}
PINS={
    (478,27):("name_conflict","1942-12-10","004",ENTRY),(478,33):("name_agrees","1940-10-15","002",ENTRY),
    (478,44):("name_agrees","1942-10-19","932",ENTRY),(478,45):("name_agrees","1942-12-04","732",ENTRY),
    (478,46):("name_agrees","1943-01-26","992",ENTRY),(479,3):("name_agrees","1943-09-08","749",ENTRY),
    (479,7):("name_agrees","1942-10-27","992",RES),
}
LITERAL={(478,r):n for r,n in ((29,1),(33,1),(34,1),(37,3),(41,8),(44,1),(45,1),(46,1))}
LITERAL.update({(479,3):1,(479,7):1,(479,8):1})
PAD=frozenset({(479,4),(479,8)})
MISSES=frozenset({(478,31),(478,40),(478,43)})
FIELDS={(478,33):("T-3",""),(478,39):("","possibly"),(479,8):("1st Lt","also AS")}


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    old=[load_old(n) for n in OLD]
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=478",archival_identifier="RG 226, Entry A1-224, Box 796",
               locator="Printed pp. 478/23–46 and 479/1–8; preserved clipped notes."),
          dict(army,key=P+"army",locator="Protected exact/padded and scoped literal comparisons; protected fields withheld."),
          dict(tech,key=P+"tech",locator="Army and reserve observation semantics and dates."),
          dict(codes,key=P+"codes",locator="Civilian status/occupation categories, not named workplaces.")]
    for k,key in {
        "voa":"primo-levi-vacirca-voa-b976","trieste":"tuscany-vacirca-oss-b976","italy":"italian-mfa-vacirca-b976",
        "enamel":"enamel-arts-vaiksnoras-b976","warrior":"lithuanian-military-vaivada-b976","jaunimas":"jaunimas-vaivada-b976",
        "thai":"cambridge-reynolds-vaivananda-b976","greek":"elia-vakakas-oss-roster-b976","fpu":"franklin-pierce-valakis-b976",
        "oral":"loc-vallimarescu-oral-history-b977","adst":"adst-vallimarescu-dominican-reader-b977",
    }.items():
        docs.append(dict(prior_item(old,"sources",key),key=P+k))
    entries=(
        ("strada","https://italianamericanimprints.omeka.net/items/show/299","La Strada, September 1937, anno 1, no. 4",
         "La Strada Publishing Co.","Periconi Collection","1937-09","Issue credit names Vacirca as director.",A),
        ("solco","https://italianamericanimprints.omeka.net/items/show/81","Il Solco, September 1927, anno 1, no. 9",
         "Il Solco Publishing Co.","Periconi Collection","1927-09","Issue credit names Vacirca as director.",A),
        ("nuovo","https://www.cambridge.org/core/journals/international-labor-and-working-class-history/article/clandestine-circulation-in-fascist-italy-of-an-italian-american-antifascist-newspaper-the-case-of-il-nuovo-mondo/A2D9827B16F9B71CB7F77F5235DAB4D6",
         "The Clandestine Circulation in Fascist Italy of an Italian American Antifascist Newspaper: The Case of Il Nuovo Mondo",
         None,"Cambridge University Press",None,"Discussion of Vacirca's collaboration and fundraising tours.",C),
        ("liberti","https://www.icsaicstoria.it/wp-content/uploads/2018/02/Liberti_-Fascisti_e_antifascisti_di_Oppido_Mamert.pdf#page=45",
         "Fascisti e antifascisti di Oppido Mamertina tra Calabria e America","Rocco Liberti","ICSAIC",None,
         "Printed p. 44; consular account separates former editorial work from paid article contributions.",C),
        ("cleveland","https://core.ac.uk/download/pdf/301555497.pdf#page=137",
         "Cleveland State University study of Lithuanian Americans in Cleveland",None,"Cleveland State University",None,
         "Printed p. 124; art-school scholarship and graduation in 1942.",C),
        ("vilnis","https://www.spauda2.org/vilnis/archive/1942/1942-04-02-VILNIS.pdf#page=9",
         "Vilnis English Section, 2 April 1942",None,"Vilnis","1942-04-02",
         "Printed p. 5; reports the Week staff departure and a government position; surrounding editorial accusations not evidence.",C),
        ("flight","https://diaspora.archyvai.lt/en/funds/18/doc614","Antano Vaivados archyvas",None,
         "Lithuanian diaspora documents around the world",None,"Collection inventory: signed flight appeal, 10 June 1935, as association secretary.",B),
        ("vakakas","https://uswarmemorials.org/html/people_details.php?PeopleID=24834","Sotirios G. Vakakas",
         None,"United States War Memorials",None,"Individual memorial register corroborates wartime unit and grade only.","D_correlative_or_secondary"),
        ("merrimac","https://ldsgenealogy.com/MA/books/Town-Annual-Report-of-the-Officers-of-the-Town-of-Merrimac-1940-part-6.htm",
         "Town Annual Report of the Officers of the Town of Merrimac, 1940: school report",
         "Town of Merrimac","Town of Merrimac (digitized transcription)",None,"Printed p. 142 and graduating class roster; exact initial and American University scholarship.",A),
        ("fraternity","https://www.alphasigmaphiarchives.org/wp-content/uploads/2017/08/1991_Fall.pdf#page=6",
         "Alpha Sigma Phi, Fall 1991: 1941 initiation anniversary",None,"Alpha Sigma Phi Archives","1991",
         "Golden anniversary list, American chapter; exact middle initial.",B),
        ("chapter","https://www.alphasigmaphiarchives.org/wp-content/uploads/2017/08/1942_Dec.pdf#page=46",
         "The Alpha of Alpha Kappa Pi, December 1942",None,"Alpha Sigma Phi Archives","1942-12",
         "Printed p. 44; Alpha Iota, American University; chapter roster uses a different middle initial.",C),
    )
    for k,url,title,author,publisher,date,loc,q in entries:
        docs.append(source(P+k,url,title,author,publisher,date,loc,q))
    orgs=[]
    for k,r,affkey in (
        ("voa","Vincenzon Vacirca","vincenzo-vacirca-voa-b976"),
        ("strada","Vincenzon Vacirca","vincenzo-vacirca-la-strada-b976"),
        ("art","Anthony Vaiksnoras","anthony-vaiksnoras-cleveland-art-b976"),
        ("naujienos","Anthony S Vaivada","anthony-vaivada-naujienos-b976"),
        ("cic","Anthony S Vaivada","anthony-vaivada-cic-b976"),
        ("harvard","Serban Vallimarescu","serban-vallimarescu-harvard-b977"),
        ("army","Serban Vallimarescu","serban-vallimarescu-army-b977"),
    ):
        aff=prior_item(old,"affiliations",affkey)
        old_org=prior_item(old,"organizations",aff["organization_key"])
        oid,=db.execute("""SELECT DISTINCT a.organization_id FROM affiliations a JOIN person_entities USING(person_id)
                          JOIN organizations o USING(organization_id) WHERE display_name=? AND canonical_name=?""",
                        (r,old_org["canonical_name"])).fetchone()
        orgs.append(existing_org(db,P+k,oid))
    for k,n,sector,kind,place in (
        ("nuovo","Il Nuovo Mondo","journalism_and_media","newspaper",("New York","New York","United States")),
        ("solco","Il Solco","journalism_and_media","monthly periodical",("New York","New York","United States")),
        ("week","Lithuanian American Week","journalism_and_media","newspaper",(None,None,"United States")),
        ("flight","American Lithuanian Trans-Atlantic Flight Association","labor_nonprofit_and_religion","community aviation association",(None,None,"United States")),
    ):
        city,region,country=place
        orgs.append(dict(key=P+k,canonical_name=n,historical_name=n,sector=sector,organization_type=kind,city=city,state_or_region=region,country=country))
    au_rows=db.execute("""SELECT organization_id FROM organizations WHERE canonical_name='American University'
                          ORDER BY organization_id LIMIT 2""").fetchall()
    if len(au_rows)==1:
        orgs.append(existing_org(db,P+"au",au_rows[0][0]))
    else:
        orgs.append(dict(key=P+"au",canonical_name="American University",historical_name="American University",
                         sector="academia_and_research",organization_type="university",city="Washington",state_or_region="District of Columbia",country="United States",
                         normalization_notes="Named university in the Merrimac school report, distinct from the fraternity chapter."))
    additions={
        (478,25):[
            result("nuovo","Il Nuovo Mondo","Editor","employment","high",C,"Before the later paid contribution arrangement; exact editorial term not dated.",
                   EARLY,"The historical study describes Vacirca leaving the paper's editorial staff in the late 1920s.",
                   "The directorship and subsequent paid article contributions are distinct; the exact starting date is unstated.",("liberti",),("nuovo",),field="named"),
            result("nuovo","Il Nuovo Mondo","Paid contributing writer","professional_affiliation","high",C,
                   "Late 1920s, following his departure from the editorial staff; exact contract dates unstated.",EARLY,
                   "The consular account quoted in the study distinguishes paid articles from editorial duties.",
                   "Compensation is explicit; a salaried or continuous staff position in this later period is not.",("liberti",),("nuovo",)),
            result("solco","Il Solco","Director","employment","high",A,"Directorial credit on the September 1927 issue; full payroll or tenure not dated.",
                   EARLY,"A surviving issue credits Vacirca as director of Il Solco.","The issue dates the role, not its full duration.",("solco",),field="named"),
        ],
        (478,29):[
            result("week","Lithuanian American Week","Newspaper staff member; title unstated","employment","medium",C,
                   "Reported as having left by 2 April 1942; start date and assignment following the departure are unconfirmed.",EARLY,
                   "A contemporary newspaper reports that Vaivada left the Week staff for a War Department position.",
                   "This report cites an announcement by the Week; it does not establish an exact War Department job title or OSS transfer.",
                   ("vilnis",),("jaunimas","warrior"),last=True,field="named"),
            result("flight","American Lithuanian Trans-Atlantic Flight Association","Association secretary","professional_affiliation","medium",B,
                   "Appeal signed on 10 June 1935; no full appointment term or pay evidence.",EARLY,
                   "The diaspora collection inventory attributes a signed fundraising letter to Antanas Vaivada as secretary.",
                   "Archive collection context supports the name variant; an association title is not proof of employment.",("flight",),("warrior",)),
        ],
        (479,7):[
            result("au","American University","Student","student","high",B,"Scholarship awarded in 1940; American chapter affiliation in 1941. No degree or end date established.",
                   EARLY,"Merrimac's report records his American University scholarship, and the fraternity register puts Armand I Vallieres in the American chapter.",
                   "The 1942 chapter report uses J and is a contextual lead. Student status at Army Reserve intake was not an enrollment date.",
                   ("merrimac","fraternity"),("chapter","army"),location=("Washington","District of Columbia","United States")),
        ],
    }
    refs={(478,25):("voa","trieste","italy","strada","solco","nuovo","liberti"),(478,27):("enamel","cleveland"),
          (478,29):("warrior","jaunimas","vilnis","flight"),(478,30):("thai",),(478,31):("greek","vakakas"),(478,32):("fpu",),
          (479,7):("merrimac","fraternity","chapter"),(479,8):("oral","adst")}
    scope=set(PINS)|set(LITERAL)|PAD|MISSES
    variants={(478,25):["Vincenzo Vacirca"],(478,27):["Anthony J. Vaiksnoras"],(478,29):["Antanas Vaivada"],
              (478,30):["Wichian Waiwanon"]}
    batch=None
    for page in (478,479):
        cases={r:(v[0],BOX,v[2],1,v[3],v[4],variants.get((pg,r)),v[5],f"Box 796: {v[6]}",
                  (("army","tech","codes") if (pg,r) in scope else ())+refs.get((pg,r),()),additions.get((pg,r),[]))
               for (pg,r),v in ROWS.items() if pg==page}
        bits=assemble(db,started,completed,docs,orgs,cases,prefix=P,access_date=DATE,page=page,
                      reviewer="Before OSS: Box 796 dated editorial work and corroborated education")
        if batch is None:
            batch=bits
        else:
            for key in ("affiliations","claims","person_updates","research_attempts"):
                batch[key].extend(bits[key])

    def amend(table,key,**fields):
        batch[table].append(dict(prior_item(old,table,key),**fields))

    def cite(key,statement,timing,support,context=(),**fields):
        amend("claims",key,claim_text=statement,evidence_paraphrase=statement,evidence_excerpt=None,
              identity_match_assessment=statement,match_notes=statement,temporal_assessment=timing,
              sources=[dict(source_key=P+k) for k in support]+[dict(source_key=P+k,support_type="context_only") for k in context],**fields)

    for pos,slug,old_batch in (
        ((478,27),"anthony-vaiksnoras",976),((478,33),"filippo-a-valastro",976),((478,44),"charles-b-valentino",976),
        ((478,45),"matthew-a-valenza",976),((478,46),"florencio-a-valenzuela",976),((479,3),"neal-a-valiant",977),
        ((479,7),"armand-i-vallieres",977),
    ):
        note=ROWS[pos][5]
        timing="Historical intake category, not dates of work, employment or enrollment."
        amend("affiliations",f"{slug}-occupation-b{old_batch}",relationship_type="unknown",start_date=None,end_date=None,
              pre_oss_temporal_basis=OPEN,date_precision=timing,research_notes=note)
        cite(f"occupation-{slug}-b{old_batch}",note,timing,("army","codes"),("tech",),claim_type="occupation")
    amend("affiliations","vincenzo-vacirca-voa-b976",organization_key=P+"voa",end_date=None,pre_oss_temporal_basis="probable_immediate",
          date_precision="Recorded in the Italian Section in 1942, exact dates of hiring/departure and OSS assignment unconfirmed.",research_notes=VACIRCA)
    cite("immediate-vincenzo-vacirca-voa-b976","Vacirca is documented as a 1942 Voice of America Italian Section staff member.",
         "The 1942 section roster and later collaborator reference do not date a transfer.",("voa",),("trieste",))
    amend("affiliations","vincenzo-vacirca-la-strada-b976",organization_key=P+"strada",start_date=None,end_date=None,
          date_precision="Directorial credits in 1937; exact tenure remains unknown.",research_notes=VACIRCA)
    cite("other-vincenzo-vacirca-la-strada-b976","Vacirca was credited as director of La Strada in 1937.",
         "The published issue supports a dated role, not an exact start or end date.",("strada","italy"))
    cite("identity-vincenzo-vacirca-b976",VACIRCA,"The print credit and WWII work are independently supported, not an uninterrupted appointment.",
         ("index","strada","voa","trieste"),("liberti",))
    amend("affiliations","anthony-vaiksnoras-cleveland-art-b976",organization_key=P+"art",
          date_precision="Graduated in 1942 before Army service; exact term dates unstated.",research_notes=VAIKS)
    cite("student-anthony-vaiksnoras-b976","Anthony J. Vaiksnoras graduated from the Cleveland School of Art in 1942.",
         "Scholarship and graduation do not name a civilian employer.",("enamel","cleveland"),("army",))
    cite("identity-anthony-vaiksnoras-army-b976",VAIKS,"The private comparison dates the qualified Army observation to December 1942.",
         ("index","army","enamel"),("cleveland",),claim_confidence="medium",publication_status="publish_qualified")
    amend("affiliations","anthony-vaivada-naujienos-b976",organization_key=P+"naujienos",start_date=None,end_date=None,
          last_civilian_pre_service=False,pre_oss_temporal_basis=EARLY,date_precision="City editor documented in 1940; full employment dates unknown.",research_notes=VAIVADA)
    cite("last-civilian-anthony-vaivada-naujienos-b976","Vaivada was documented as city editor of Naujienos in 1940.",
         "The later Week staff report makes this an earlier employer, not the last established position.",("jaunimas",),("vilnis","warrior"),claim_type="other_pre_oss_affiliation")
    amend("affiliations","anthony-vaivada-cic-b976",organization_key=P+"cic",start_date=None,end_date=None,pre_oss_temporal_basis=OPEN,
          date_precision="Joined the Army in 1942; CIC officer documented by 1945. Date of assignment to CIC or relationship to OSS unstated.",research_notes=VAIVADA)
    cite("wartime-anthony-vaivada-cic-b976","Vaivada joined the Army in 1942; the military study independently documents CIC service by 1945.",
         "The first Army date is not the effective date of a CIC posting or of OSS entry.",("warrior",),("vilnis",))
    cite("identity-anthony-s-vaivada-b976",VAIVADA,"Two different newspapers and the later wartime Army work are not a proven transfer.",
         ("index","jaunimas","vilnis","warrior"),("flight",))
    cite("identity-armand-i-vallieres-army-b977",VALLIERES,"School scholarship, later chapter membership and reserve intake are separate observations.",
         ("index","army","merrimac","fraternity"),("chapter",))
    amend("affiliations","serban-vallimarescu-harvard-b977",organization_key=P+"harvard",start_date=None,end_date=None,
          date_precision="1942 B.A. reported in the biographical header; the oral history refers to a broader period. No inferred enrollment endpoint.",research_notes=VALLIMARESCU)
    amend("affiliations","serban-vallimarescu-army-b977",organization_key=P+"army",pre_oss_temporal_basis=OPEN,
          date_precision="Army service 1942–45; the interview does not give the effective date of entry into OSS.",research_notes=VALLIMARESCU)
    cite("identity-serban-vallimarescu-b977",VALLIMARESCU,"Pre-service education, wartime duty and post-discharge employment are distinct.",("index","oral","adst"),("army",))
    cite("student-serban-vallimarescu-harvard-b977","Vallimarescu reports Harvard attendance; the biographical header lists a B.A. in 1942.",
         "The oral history includes a broader period reference that does not independently date the exact degree or enrollment endpoint.",("adst","oral"))
    for pos,u,a in zip(ROWS,batch["person_updates"],batch["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[pos]
        if status==ID or pos in {(478,25),(478,27),(478,29),(478,30),(478,31),(479,7),(479,8)}:
            u["archival_review_priority"]="high"
        a.update(key=f"{P}attempt-{pos[0]}-{pos[1]}",query_variant_type="box796_documentary_review",
                 query_text=f'"{name}": Box 796 p. {pos[0]}/{pos[1]}; exact or variant OSS identity, earlier work, periodicals and institutional records.',
                 research_notes=note,rejection_reasons=note,candidate_sources_rejected=int(status==ID or pos in {(478,28),(478,29),(478,32),(479,8)}))
    EvidenceBundle.model_validate(batch)
    verify_cohort(db,archive,box=BOX,location=LOCATION,printed={pos:PrintedRow(v[0],v[1],*FIELDS.get(pos,("",""))) for pos,v in ROWS.items()},
                  pinned=PINS,literal=LITERAL,padded_misses=PAD,exact_misses=MISSES,
                  spelling_checks={(478,27):("V","IKSNORAS","ANTHONY","JR")})
    return batch


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--database",type=Path,required=True)
    cli.add_argument("--army-archive",type=Path,required=True)
    cli.add_argument("--started",required=True)
    cli.add_argument("--completed",required=True)
    cli.add_argument("--output",type=Path,default=OUT)
    args=cli.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
