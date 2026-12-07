"""Review all 28 Box 759 filings and retain dated, source-specific relationships."""

import argparse
from collections import Counter
from contextlib import closing
from datetime import datetime
import json
from pathlib import Path
import sqlite3

from oss_research.evidence import EvidenceBundle
from oss_research.sources.army_bulk import ARMY_BULK_SHA256, _tokens, _verified_scan, historical_entry_date
from oss_research.sources.army_name_leads import NameProbe, scan_name_leads_bounded
from scripts.compare_reviewed_army_fields import plan
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C
from scripts.generate_batch1163_page253_documentary import result
from scripts.generate_batch1166_page256_documentary import assemble
from scripts.generate_batch1276_box527_recheck import ARCHIVE, existing_org
from scripts.generate_batch1280_box541_recheck import ARMY_ID
from scripts.generate_batch1388_box652_closeout import EARLY, ENTRY, OPEN, RES
from scripts.generate_batch1433_box697_closeout import H, ID, OCC, U, load_old
from scripts.generate_batch1464_box728_closeout import prior_item

BOX, PAGE, DATE, P = 759, 456, "2026-12-07", "b1495-box759-p456-"
OUT = ROOT / f"research/evidence-box759-closeout_batch-1495_{DATE}.json"
OLD = (
    "evidence-page456-erwin-summers-to-stanley-sussman-review_batch-931_2026-10-27.json",
    "evidence-page456-donald-e-sutcliffe-to-betty-h-swadley-review_batch-932_2026-10-27.json",
    "evidence-page437-snyder-to-soha-review_batch-895_2026-10-18.json",
)
AMB, PROB, CF, VER, DOC = "ambiguous", "probable", "conflicting_sources", "verified_employer_found", "documented_prewar_employer_found"
SUTH = ("Harvard identifies the Rochester lawyer Arthur Eugene Sutherland (the younger) and his wartime Army service. "
        "The 1942 directory explicitly puts the junior Arthur in Sutherland & Sutherland and lists the elder as a court "
        "referee. Cornell independently identifies the junior Rochester lawyer before the war. The unnumbered index supplies "
        "no suffix or independently corroborating identifier; a different-looking June 1943 enlisted namesake is unlinked.")
HENRY = ("Row 33 shares direct archival and field evidence with Heinrich C Soffner in Box 728. The contemporary fields "
         "of row 32 differ; the padded comparison misses. Traussnig names his earlier Vienna union work, but it is unclear "
         "whether the Vienna secretary role and the reported Carinthian union leadership were different offices of one union.")
KOSHI = ("Contemporary 1936 and 1937 newspapers identify the exact name and Kinmon Gakuen principalship. The Topaz "
         "report and 1944 Japanese American Citizens League letter distinguish wartime Navy teaching from that civilian job. "
         "The unnumbered OSS index does not supply an independent appointment, payroll record or the first OSS date.")
SWADESH = ("The scholarly memorial independently traces the linguist’s Army and OSS writing. His 1938 article has a "
           "Wisconsin byline; the May 1939 signed assembly proceedings independently name him and identify the council "
           "and project. The padded protected-field probe misses; his Army wartime roles and publications do not date "
           "initial OSS entry or establish an OSS employment contract.")
SVASTI = ("The Thai institutional biography and family curatorial exhibit independently support the candidate’s military "
          "academy, Guard service and name expansion. The exhibit prints M.C. Subhasvasti Svasti. Neither the unnumbered "
          "index nor the reviewed sources directly establishes a U.S. appointment or start date.")

# Indexed name, previous identity/status, adjudicated identity/status, finding, next action.
ROWS = {
 19:("Harold A Surle",U,ARCHIVE,U,ID,"A padded comparison misses and a literal Army lead lacks an independent marker for this filing.","Inspect the original field type, signature and wartime locality."),
 20:("Julian C Suso",U,ARCHIVE,U,ARCHIVE,"The printed SI note is preserved. It does not establish a rank, earlier role or employer.","Request the signed prior-work form and identify the context of the printed note."),
 21:("Carl L Sussman",H,OCC,H,OCC,"The exact December 1942 card is a reserve format and lists photographers. It is not an active-duty start or a studio payroll record.","Find the original studio or employer and separate reserve from active assignment."),
 22:("Harvey S Sussman",H,OCC,H,OCC,"The exact February 1943 card records a broad managers/officials category, not a named organization or exact title.","Seek the signed work and posting forms."),
 23:("Stanley Sussman","conflicting",CF,"conflicting",CF,"The protected September 1942 reserve card does not agree on name. The two literal leads do not resolve the disagreement or permit a student attribution.","Compare signed names, branch and protected field with the original personnel actions."),
 24:("Donald E Sutcliffe",H,OCC,H,OCC,"The exact April 1942 Army entry records a broad textile-manufacturing category without a named establishment.","Locate the signed work record and final civilian date; do not infer a mill from the trade."),
 25:("Philip H Suter",U,ARCHIVE,U,ID,"One literal Army result is not a corroborated match without a second locating marker.","Verify branch, full middle name and signed prior employer."),
 26:("Arthur F Sutherland",U,ARCHIVE,U,ARCHIVE,"The printed F is not a correction to E. No independently linked work record or earlier employer was identified for this filing.","Verify initials, branch and prior employer in the original folder."),
 27:("Arthur E Sutherland",U,ARCHIVE,AMB,ID,SUTH,"Obtain the original personnel-file signature, full name, rank and a dated posting; do not treat the plausible Rochester lawyer's biography as confirmed."),
 28:("Charles B Sutherland",U,ARCHIVE,U,ID,"A literal Army lead without independent corroboration does not identify the unnumbered filing or a workplace.","Compare signed name, branch, and one dated employer or assignment marker."),
 29:("Joel Sutherland",U,ARCHIVE,U,ARCHIVE,"No literal probe and independent wartime record matched this unnumbered filing.","Obtain full name and work statement; do not attach any adjacent Sutherland biography."),
 30:("Martha T Sutphin",U,ARCHIVE,U,ARCHIVE,"No accepted Army or contemporary work record links this initialized filing.","Find the dated civilian appointment, signed name and prior workplace."),
 31:("Lawson R Suttles",U,ARCHIVE,U,ARCHIVE,"The printed Suttles is legible. The exact initialized name lacks a corroborating pre-OSS workplace.","Seek a signed full name and original work history."),
 32:("Henry C Sutton",AMB,CF,AMB,CF,HENRY,"Keep all printed rows and compare original appointments before attributing the alias, military affiliation or employer."),
 33:("Henry C Sutton","confirmed",ARCHIVE,"confirmed",ARCHIVE,HENRY,"Find the union's original appointment or personnel record and the last U.S. civilian employer before Army intake."),
 34:("John H Sutton",H,ARCHIVE,H,ARCHIVE,"Two exact cards agree on October 12, 1942 but disagree on grade. They are dependent evidence; code 999 identifies no occupation or employer.","Verify the date and grade in original orders. Do not count the two cards as distinct enlistments."),
 35:("Ray C Sutton",U,ARCHIVE,U,ARCHIVE,"The padded field and literal probe yielded no accepted linkage.","Inspect the original field type and a signed dated role."),
 36:("Robert H Sutton",H,OCC,H,OCC,"The exact November 1944 card gives stenography/typing as a broad category; fourteen literal results do not identify the employer.","Find the employer and duty start separately from the Army intake."),
 37:("Robert W Sutton",H,OCC,H,OCC,"The exact February 1942 card records a general-office clerk category, unlike Robert H. There is no named office.","Verify the signed work statement and do not merge the two Robert filings."),
 38:("Walter D Sutton",U,ARCHIVE,U,ID,"One literal candidate does not corroborate this unnumbered record.","Check the original middle name, branch and chronological identifiers."),
 39:("Walter L Sutton",U,ARCHIVE,U,ID,"The padded comparison misses; seven literal candidates do not identify this filing.","Obtain original field type and identity markers from dated records before pursuing an employer."),
 40:("Kenneth F Suydam",H,OCC,H,OCC,"The exact October 1941 record classifies cooks other than private family cooks. It does not identify a restaurant, hotel or other workplace.","Seek a named employer and dates in the original signed work history."),
 41:("Robert F Suyeoka",H,OCC,H,OCC,"The Army intake and MIS registry corroborate identity. The February 1944 class gives a school completion reference; it is military training and does not identify his electrician employer.","Find enrollment and transfer dates and the signed civilian employer."),
 42:("Ken I Suzuki",U,ARCHIVE,U,ARCHIVE,"No corroboration links this unnumbered filing with a named workplace. Koshi is not a supported variant.","Seek original spelling and a dated independent appointment."),
 43:("Koshi Suzuki",PROB,DOC,PROB,DOC,KOSHI,"Verify the original OSS appointment or consulting relationship; neither Navy instruction nor prior school leadership proves it."),
 44:("M C Svasti",PROB,ARCHIVE,PROB,ID,SVASTI,"Compare the source folder with independently dated British and Thai appointments before assigning a final pre-OSS affiliation."),
 45:("Morris H Swadesh",H,VER,H,VER,SWADESH,"Verify each Mexican appointment's tenure and the first official OSS role; do not read a joint publication as a transfer date."),
 46:("Betty H Swadley",U,ARCHIVE,U,ARCHIVE,"No accepted literal Army or independent historical role identifies the unnumbered filing.","Seek a dated appointment, full signed name and prior work history."),
}
OCCS={21:("carl-l-sussman",931),22:("harvey-s-sussman",931),24:("donald-e-sutcliffe",932),
      36:("robert-h-sutton",932),37:("robert-w-sutton",932),40:("kenneth-f-suydam",932),41:("robert-f-suyeoka",932)}
PIN={
 21:("name_agrees","1942-12-08","056",RES),22:("name_agrees","1943-02-09","097",ENTRY),
 23:("name_conflict","1942-09-20","992",RES),24:("name_agrees","1942-04-15","619",ENTRY),
 33:("name_agrees","1943-12-06","105",ENTRY),34:("name_agrees","1942-10-12","999",ENTRY),
 36:("name_agrees","1944-11-11","137",ENTRY),37:("name_agrees","1942-02-25","105",ENTRY),
 40:("name_agrees","1941-10-17","226",ENTRY),41:("name_agrees","1944-01-03","497",ENTRY),
}
PAD={19,32,35,39,45}
HITS={19:1,21:1,22:2,23:2,24:2,25:1,27:1,28:1,32:3,33:3,34:13,36:14,37:19,38:1,39:7,40:1,41:1,45:1}
MEXICO={ "ipn":"ipn-b932","enah":"enah-b932","consejo":"consejo-lenguas-b932","asuntos":"asuntos-indigenas-b932" }


def verify(db,archive):
    rows=db.execute("""
      SELECT s.source_row_number,s.display_name,coalesce(s.rank_raw,''),coalesce(s.notes_raw,''),s.archive_location,
             p.identity_status,s.source_record_id,p.person_id,s.last_name,s.first_name,s.middle_name_or_initial,s.suffix,
             coalesce(s.serial_number_normalized,'')
      FROM source_records s JOIN person_source_links USING(source_record_id)
      JOIN person_entities p USING(person_id) WHERE s.box_number=? AND s.source_page=? ORDER BY 1
    """,(BOX,PAGE)).fetchall()
    if len({x[7] for x in rows})!=28 or [x[:6] for x in rows]!=[
        (r,v[0],"","SI" if r==20 else "","230/86/41/06",v[1]) for r,v in ROWS.items()]:
        raise ValueError("Box 759 original index or prior identity map changed.")
    pos={x[6:8]:x[0] for x in rows}
    plans, info=plan(db,456,456,True)
    scoped={pos[k]:v for k,v in info.items() if k in pos}
    if set(scoped)!=set(PIN)|PAD or any(v["shared_identifier"] or
           (v["comparison_basis"]=="seven_digit_zero_padded_lead")!=(r in PAD) for r,v in scoped.items()):
        raise ValueError("Box 759 protected comparison plan changed.")
    selected={k:[v for v in vals if (v.source_record_id,v.person_id) in pos] for k,vals in plans.items()}
    cards=_verified_scan(archive,{k:v for k,v in selected.items() if v},ARMY_BULK_SHA256)[0]
    actual=Counter((pos[c.source_record_id,c.person_id],c.alignment,historical_entry_date(c.entry_date_code),
                    c.occupation_code,c.card_layout) for c in cards)
    if actual!=Counter({(r,*v):2 if r==34 else 1 for r,v in PIN.items()}):
        raise ValueError("Box 759 pinned Army comparisons changed.")
    literal={}
    for off in range(0,len(rows),24):
        literal.update(scan_name_leads_bounded(archive,{
            x[0]:NameProbe(tuple(_tokens(" ".join(filter(None,x[8:12])))),x[12],True) for x in rows[off:off+24]}))
    if any(v.saturated for v in literal.values()) or {k:len(v.leads) for k,v in literal.items() if v.leads}!=HITS:
        raise ValueError("Box 759 literal comparisons changed.")
    ids={x[0]:x[7] for x in rows}
    prior=db.execute("""SELECT person_id FROM person_source_links JOIN source_records USING(source_record_id)
                        WHERE source_page=437 AND source_row_number=43""").fetchall()
    if prior!=[(ids[33],)] or ids[32]==ids[33]:
        raise ValueError("Box 759 earlier Soffner linkage changed.")


def documentary_sources(old):
    idx,army,tech,codes=official()
    docs=[dict(idx,key=P+"index",stable_url=idx["stable_url"]+"#page=456",
               archival_identifier="RG 226, Entry A1-224, Box 759",locator="Printed p. 456, rows 19–46; visually checked."),
          dict(idx,key=P+"soffner-index",stable_url=idx["stable_url"]+"#page=437",
               archival_identifier="RG 226, Entry A1-224, Box 728",locator="Printed p. 437, row 43, linked Heinrich C Soffner filing."),
          dict(army,key=P+"army",locator="Box 759 exact-field, comparison-only padded and literal comparisons."),
          dict(tech,key=P+"tech",locator="PDF images 44–46; reserve, accession and civilian-occupation field definitions."),
          dict(codes,key=P+"codes",locator="Army occupation code definitions; not employer records.")]

    def add(key,url,title,author,pub,date,loc,quality):
        docs.append(source(P+key,url,title,author,pub,date,loc,quality))

    def prior(k,alias):
        docs.append(dict(prior_item(old,"sources",k),key=P+alias))

    add("directory","https://www.libraryweb.org/rochcitydir/images/1942/1942s.pdf#page=101","Rochester city directory, 1942",
        None,"Rochester Public Library / Monroe County Library System","1942",
        "PDF image 101, Sutherland & Sutherland entry and separately listed court referee. No residential data reproduced.",A)
    add("hollis","https://hollisarchives.lib.harvard.edu/catalog/law00095","Arthur E. Sutherland papers, 1923–1972",None,
        "Harvard Law School Library",None,"LAW.MMC.095; biographical dates, Rochester practice, earlier clerkship and wartime Army service.",B)
    add("cornell","https://ecommons.cornell.edu/server/api/core/bitstreams/92243018-d8f9-4fd4-b731-ed4644cbc667/content#page=31",
        "Cornell University Law School catalog",None,"Cornell University Library",None,
        "PDF image 31; dated 1938 entry identifying Arthur E. Sutherland Jr. as a Rochester member of the New York bar.",B)
    add("yearbook","https://www.e-yearbook.com/yearbooks/Harvard_Law_School_Yearbook/1954/Page_1.html",
        "Harvard Law School yearbook, 1954","Harvard Law School","E-Yearbook digital copy","1954",
        "Faculty biography for Arthur E. Sutherland; earlier Holmes clerkship, Rochester law practice and Army career.",B)
    add("traussnig","https://dokumen.pub/militrischer-widerstand-von-auen-sterreicher-in-us-armee-und-kriegsgeheimdienst-im-zweiten-weltkrieg-9783205203438-9783205200864.html",
        "Militärischer Widerstand von außen","Florian Traussnig","Böhlau Verlag","2016",
        "Chapter text before notes 151–153 identifies the earlier Vienna union secretaryship; the relationship to the Carinthian office is not stated.",C)
    prior("washington-post-henry-sutton-b895","post")
    prior("nara-oss-awards-104-10165-10120-b895","award")
    prior("java-mis-registry-b932","registry")
    add("nikkei","https://discovernikkei.org/en/resources/military/12302/","Robert F. Suyeoka military experience entry",None,
        "Japanese American National Museum / Discover Nikkei",None,
        "Robert F. Suyeoka, Hawaiʻi and 1944 training context; not an independently dated civilian work record.",B)
    prior("topaz-project-report-b932","topaz")
    prior("kinmon-landmark-report-b932","kinmon-report")
    add("kinmon-news","https://digicoll.lib.berkeley.edu/record/115036/files/jan_19370729.pdf#page=2",
        "The Japanese American News, July 29, 1937",None,"Bancroft Library, University of California, Berkeley","1937-07-29",
        "PDF image 2; identifies Koshi Suzuki as Kinmon Gakuen principal.",C)
    add("school-chair","https://digicoll.lib.berkeley.edu/record/114800/files/jan_19361128.pdf#page=4",
        "The Japanese American News, November 28, 1936",None,"Bancroft Library, University of California, Berkeley","1936-11-28",
        "PDF image 4, education conference report; election of Koshi Suzuki as chair.",C)
    add("navy-letter","https://digicoll.lib.berkeley.edu/record/181880/files/cubanc_35_2_01242139ta.pdf#page=55",
        "Japanese American Citizens League letter about language schools","Japanese American Citizens League",
        "Bancroft Library, University of California, Berkeley","1944-03-15",
        "PDF image 55; writer reports Koshi Suzuki currently teaching at the Navy Language School in Boulder.",B)
    prior("pridi-institute-svasti-b932","pridi")
    prior("thai-foreign-policy-b932","thai-mfa")
    add("svasti-exhibit","https://www.cinemaoasis.com/en/gallery/foreign-lands-2/","Foreign Lands: M.C. Subhasvasti Svasti",
        None,"Cinema Oasis, family album exhibition",None,
        "Curatorial biography identifies the candidate with title and describes academy and police training.",D_QUALITY)
    prior("swadesh-language-obituary-b932","memorial")
    add("wisconsin-byline","https://www.cambridge.org/core/journals/language/article/abs/bibliography-of-american-indian-linguistics-19361937/4A9B04CD28C0B38536C6E318960634BF",
        "Bibliography of American Indian Linguistics 1936–1937","Morris Swadesh",
        "Language / Linguistic Society of America","1938-12","Contemporary contributor byline identifies University of Wisconsin.",B)
    add("wisconsin-history","https://files.eric.ed.gov/fulltext/ED366200.pdf#page=25",
        "Linguistics in the midwestern region","Braj B. Kachru","ERIC",None,
        "PDF image 25; 1938 appointment shared between linguistics and anthropology.",C)
    add("assembly","https://revistas.inah.gob.mx/index.php/antropologia/article/download/20810/22219/43771#page=3",
        "Acta de la Primera Asamblea de Filólogos y Lingüistas de México","Primera Asamblea de Filólogos y Lingüistas de México",
        "Instituto Nacional de Antropología e Historia","1939-05-17",
        "Signed resolutions VII–IX and signatory list; contemporary document reproduced by INAH.",A)
    add("inah-history","https://inah.gob.mx/boletines/la-loteria-nacional-dedica-billete-y-sorteo-al-85-aniversario-de-la-escuela-nacional-de-antropologia-e-historia",
        "INAH history of the Escuela Nacional de Antropología e Historia",None,
        "Instituto Nacional de Antropología e Historia","2023",
        "Institutional chronology: anthropology department at the IPN from 1938, formal INAH assignment in 1942, ENAH name from 1946.",B)
    return docs


D_QUALITY="D_correlative_or_secondary"


def build(db,archive,started,completed):
    if datetime.fromisoformat(completed)<datetime.fromisoformat(started):
        raise ValueError("Review completion precedes start.")
    verify(db,archive)
    old=[load_old(f) for f in OLD]
    orgs=[existing_org(db,P+"army-org",ARMY_ID)]
    for key,name,kind,sector,city,region,country,note in (
        ("rochester","Sutherland & Sutherland","law partnership","law","Rochester","New York","United States","The 1942 city directory names the junior Arthur and Andrew R. in the partnership and lists the senior Arthur separately as a court referee."),
        ("supreme","Supreme Court of the United States","court","federal_government","Washington","District of Columbia","United States","Law clerk to Justice Oliver Wendell Holmes Jr.; distinct from the later Rochester practice."),
        ("central-union","Zentralverein kaufmännischer Angestellter","trade union","labor_nonprofit_and_religion","Vienna",None,"Austria","Name as given in Traussnig. Relationship to the particular Carinthian union office has not been established."),
        ("schools-assn","Northern California Japanese Language School Association","education association","academia_and_research","San Francisco","California","United States","English description from the 1936 contemporary report. Office-holding is not inferred to be paid employment."),
        ("assembly-org","Primera Asamblea de Filólogos y Lingüistas de México","scholarly assembly","academia_and_research","Mexico City",None,"Mexico","The May 1939 signatory roll is separate from the later 29th International Congress of Americanists."),
    ):
        orgs.append(dict(key=P+key,canonical_name=name,historical_name=name,organization_type=kind,sector=sector,
                         city=city,state_or_region=region,country=country,normalization_notes=note))
    for k in ("wisconsin-existing-b932","kinmon-gakuen-b932","naval-intelligence-language-school-b932",
              "misls-existing-b932","rma-woolwich-b932",*MEXICO.values()):
        orgs.append(prior_item(old,"organizations",k))
    refs={27:("directory","hollis","cornell","yearbook"),32:("soffner-index","award"),
          33:("soffner-index","award","post","traussnig"),34:("tech","codes"),
          41:("registry","nikkei"),43:("kinmon-news","school-chair","navy-letter","topaz","kinmon-report"),
          44:("pridi","thai-mfa","svasti-exhibit"),45:("wisconsin-byline","wisconsin-history","assembly","memorial")}
    cases={}
    for r,(name,_,prior,identity,status,notes,follow) in ROWS.items():
        roles=[]
        if r in {*OCCS,34}:
            _,day,_,layout=PIN[r]
            early=day<"1942-06-13"
            reserve=layout==RES
            wording="Army reserve accession; activation unknown" if reserve else "Army accession; first posting unknown"
            detail=("The reserve card does not date active-duty entry." if reserve else
                    "The accession date does not identify first posting, OSS transfer, or civilian work end.")
            if r==34:
                detail+=" Two same-date official cards disagree on grade; no grade or code 999 is inferred."
            roles.append(result("army-org","U.S. Army",wording,"military_assignment","high" if early else "medium",A,
                                "Record dates Army accession; no OSS accession date",EARLY if early else OPEN,
                                f"The exact Army {'reserve record' if reserve else 'card'} dates the accession to {day}.",
                                detail,("army","tech"),start=day))
        if r==27:
            roles.extend([
                result("rochester","Sutherland & Sutherland","Lawyer (candidate)","employment","medium",A,
                       "Rochester practice documented through 1941; published 1942 directory, precise tenure with this firm unknown",
                       EARLY,"The 1942 directory lists Arthur E Sutherland Jr. with Sutherland & Sutherland.",
                       "Harvard dates the practice through 1941; a 1942 directory does not establish he was still at the firm after Army entry.",
                       ("directory","hollis"),("cornell","yearbook"),field="named",location=("Rochester","New York","United States")),
                result("supreme","Supreme Court of the United States","Law clerk to Justice Oliver Wendell Holmes Jr. (candidate)",
                       "government_assignment","medium",B,"Reported in 1927–28",EARLY,
                       "The Harvard finding aid and later faculty biography identify the junior Sutherland as Justice Holmes’s clerk.",
                       "This is an earlier position of the candidate, not the last civilian affiliation and not an independently confirmed OSS identity.",
                       ("hollis","yearbook"),start="1927",end="1928",location=("Washington","District of Columbia","United States")),
            ])
        if r==33:
            roles.append(result("central-union","Zentralverein kaufmännischer Angestellter","Union secretary (reported)",
                                "professional_affiliation","medium",C,"Reported before wartime exile; exact dates unknown",EARLY,
                                "Traussnig identifies Heinz Soffner, later Henry Sutton, as a former secretary of the Vienna white-collar union.",
                                "The published sources do not show a salary, exact dates, or whether this and the Carinthian office describe one or two branches.",
                                ("traussnig",),("post","award"),location=("Vienna",None,"Austria")))
        if r==43:
            roles.append(result("schools-assn","Northern California Japanese Language School association",
                                "Elected chair","professional_affiliation","medium",C,"Elected at the November 1936 conference",EARLY,
                                "The Japanese American News identifies Koshi Suzuki as the association's newly elected chair and Kinmon Gakuen principal.",
                                "The chairmanship is a distinct civic/professional affiliation; the newspaper gives no salary or tenure.",
                                ("school-chair",),("kinmon-news","navy-letter"),location=("San Francisco","California","United States")))
        if r==45:
            roles.append(result("assembly-org","Primera Asamblea de Filólogos y Lingüistas",
                                "Signatory to the assembly resolutions","professional_affiliation","high",A,
                                "Signed resolutions dated May 17, 1939; one documented conference",EARLY,
                                "The original assembly resolutions list Dr. Morris Swadesh among the signatories on May 17, 1939.",
                                "This conference is not employment at the sponsoring IPN or proof of his first Council post.",
                                ("assembly",),("wisconsin-byline","memorial"),location=("Mexico City",None,"Mexico")))
        entity_name="Heinrich C Soffner" if r==33 else name
        cases[r]=(entity_name,BOX,prior,3 if r==33 else 1,identity,status,None,notes,"Box 759: "+follow,
                  ("army",*refs.get(r,()),*(("tech","codes") if r in OCCS else ())),roles)
    b=assemble(db,started,completed,documentary_sources(old),orgs,cases,prefix=P,page=PAGE,access_date=DATE,
               reviewer="Before OSS: Box 759 institutional, historical-name and Army-date review")

    def amend(table,key,**values):
        b[table].append(dict(prior_item(old,table,key),**values))

    def cite(*support,context=()):
        return [dict(source_key=P+k) for k in support]+[
            dict(source_key=P+k,support_type="context_only") for k in context]

    for claim in [*b["affiliations"],*b["claims"]]:
        if claim["key"] in {P+"27-1",P+"27-2",P+"27-1-claim",P+"27-2-claim"}:
            # The career is documented for a plausible candidate, not for the unnumbered filing.
            claim.update(claim_confidence="low",publication_status="withheld_low_confidence")

    for r,(stem,batch) in OCCS.items():
        timing=f"{PIN[r][1]} dates Army {'reserve accession' if r==21 else 'intake'}, not the end of civilian work."
        amend("affiliations",f"{stem}-occupation-b{batch}",end_date=None,pre_oss_temporal_basis=OPEN,
              relationship_type="unknown",employer_name_status=None,date_precision=timing,research_notes=timing)
        amend("claims",f"occupation-{stem}-row{r}-b{batch}",evidence_excerpt=None,temporal_assessment=timing,
              identity_match_assessment=ROWS[r][5],match_notes=ROWS[r][5],sources=cite("army","codes",context=("tech",)))
    amend("claims","identity-john-h-sutton-b932",
          claim_text="Two exact Army accession cards agree on October 12, 1942 for John H Sutton, but disagree in grade.",
          evidence_excerpt=None,evidence_paraphrase=ROWS[34][5],identity_match_assessment=ROWS[34][5],
          match_notes=ROWS[34][5],temporal_assessment="The bulk date order is month-day-year, not day-month-year.",
          sources=cite("index","army",context=("tech","codes")))
    amend("claims","conflict-henry-c-sutton-row32-b932",evidence_excerpt=None,evidence_paraphrase=HENRY,
          identity_match_assessment=HENRY,match_notes=HENRY,sources=cite("index","soffner-index","award",context=("army",)))
    amend("affiliations","suyeoka-misls-b932",start_date=None,
          date_precision="February 1944 listed class completion; enrollment and immediate OSS sequence not dated.",
          research_notes=ROWS[41][5])
    amend("claims","other-suyeoka-misls-b932",evidence_excerpt=None,temporal_assessment=ROWS[41][5],
          sources=cite("registry",context=("nikkei","army")))
    amend("claims","identity-koshi-suzuki-b932",evidence_excerpt=None,evidence_paraphrase=KOSHI,
          match_notes=KOSHI,identity_match_assessment=KOSHI,sources=cite("index","topaz","kinmon-news","navy-letter",context=("kinmon-report",)))
    amend("affiliations","koshi-kinmon-b932")
    amend("affiliations","koshi-nils-b932")
    amend("claims","last-civilian-koshi-kinmon-b932",evidence_excerpt=None,match_notes=KOSHI,
          temporal_assessment="Contemporary coverage confirms the principalship by 1937; the landmark study traces its earlier start and wartime closure. The first OSS date is unknown.",
          sources=cite("kinmon-report","kinmon-news",context=("school-chair","topaz")))
    amend("claims","other-koshi-nils-b932",evidence_excerpt=None,match_notes=KOSHI,
          temporal_assessment="Topaz departure in December 1942 and contemporary evidence of Navy teaching in March 1944; exact start day and OSS appointment unknown.",
          sources=cite("topaz","navy-letter",context=("kinmon-news",)))
    amend("claims","identity-m-c-svasti-b932",evidence_excerpt=None,evidence_paraphrase=SVASTI,
          identity_match_assessment=SVASTI,match_notes=SVASTI,sources=cite("index","pridi","thai-mfa",context=("svasti-exhibit",)))
    amend("affiliations","svasti-woolwich-b932")
    amend("claims","svasti-woolwich-claim-b932",evidence_excerpt=None,sources=cite("pridi","svasti-exhibit",context=("thai-mfa",)))
    amend("affiliations","swadesh-wisconsin-b932")
    amend("claims","swadesh-wisconsin-claim-b932",evidence_excerpt=None,identity_match_assessment=SWADESH,match_notes=SWADESH,
          temporal_assessment="The December 1938 contributor line confirms Wisconsin within the 1937–39 appointment in the memorial.",
          sources=cite("memorial","wisconsin-byline","wisconsin-history"))
    for short in MEXICO:
        timing="Reported during his 1939–41 Mexican work; not necessarily the entire interval or the last employer before service."
        if short=="enah":
            timing=("The memorial uses the later school name. INAH traces the institution to the IPN anthropology department in 1938, "
                    "with separate institutional affiliation in 1942 and the ENAH name in 1946. No independent second prewar job is established.")
        visibility={"publication_status":"withheld_low_confidence","claim_confidence":"low"} if short=="enah" else {}
        amend("affiliations",f"swadesh-{short}-b932",start_date=None,end_date=None,last_civilian_pre_service=False,
              pre_oss_temporal_basis=EARLY,date_precision=timing,research_notes=timing,**visibility)
        amend("claims",f"swadesh-{short}-claim-b932",evidence_excerpt=None,temporal_assessment=timing,
              claim_type="other_pre_oss_affiliation",match_notes=SWADESH,identity_match_assessment=SWADESH,
              sources=cite("memorial",context=("assembly","inah-history")),**visibility)
    for r,u,a in zip(ROWS,b["person_updates"],b["research_attempts"],strict=True):
        name,_,_,_,status,note,_=ROWS[r]
        priority,=db.execute("SELECT archival_review_priority FROM person_entities WHERE person_id=?",(u["person_id"],)).fetchone()
        u["archival_review_priority"]="high" if r in {23,27,32,33,34,43,44,45} else priority
        a.update(query_text=f'"{name}": Box 759 printed p. 456/{r}; official index, Army comparisons, prior reviews and cited records.',
                 query_variant_type="box759_documentary_review",rejection_reasons=note,
                 candidate_sources_rejected=int(status in {ID,CF} or r in PAD))
    EvidenceBundle.model_validate(b)
    return b


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ("database","army-archive"):
        parser.add_argument("--"+field,type=Path,required=True)
    parser.add_argument("--started",required=True)
    parser.add_argument("--completed",required=True)
    parser.add_argument("--output",type=Path,default=OUT)
    args=parser.parse_args()
    with closing(sqlite3.connect(args.database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        bundle=build(db,args.army_archive,args.started,args.completed)
    args.output.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
