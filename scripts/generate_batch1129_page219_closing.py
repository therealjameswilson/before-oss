"""Save the remaining 25 individual first reviews on printed page 219."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1114_page204_opening import C

DATE = "2026-11-30"
P = "b1129-p219-closing-"
OUTPUT = ROOT / "research/evidence-page219-closing_batch-1129_2026-11-30.json"
I, R, T = "needs_identity_review", "requires_archival_review", "needs_temporal_review"
U, M, H, Q = "unresolved", "ambiguous", "high_confidence", "probable"
HUBER = "p219-john-richard-huber-richard-huber-b1129"

# Each row preserves the earliest failing evidence question instead of claiming
# that an unsuccessful first pass exhausted NARA, CIA, and institutional sources.
ROWS = (
    (2,354,"1a6a2889-0162-5629-95bc-c158a543eca0",H,R,"Andrew Hricak/Hricka; Signal Corps and short Army field",
     "An exact name and protected comparison match the official merged-file row from November 17, 1945. It is later than OSS dissolution. The code does not establish earlier work.",
     "Look for his pre-October 1945 personnel or service file; do not project the later Army category back.",("army",)),
    (7,354,"ad4c634e-5d99-528c-af39-66bd27f55427",U,R,"Florence Nels Hubbard, Florence N. Hubbard, Florence Nels; wartime civilian work",
     "The index prints Nels in the given-name field. Contemporary directories and other Florence Hubbard hits do not link that fragment or show a dated occupation for this person.",
     "Find a signed full name and wartime department in the original jacket before testing prior-surname or longer-name hypotheses.",()),
    (8,354,"5937f99c-4296-5834-b7a9-08414ef18953",M,I,"Fred E. and Fred Hubbard; Army entry and prewar work",
     "Several Fred Hubbard Army names exist. The seven-digit field has no exact numeric match in the reviewed surviving merged file; no occupation or military organization is assigned.",
     "Identify the private field's record type, an original unit or signed middle name before comparing directory entries.",("army",)),
    (9,354,"cf9e08ca-e3bf-5310-bbc5-45834c15a849",U,R,"Josephine Hubbard and J. Hubbard; OSS and 1940–44 work",
     "Index and wartime occupation searches do not identify this Josephine Hubbard independently. A wartime reference to Josephine alone is not a surname or personnel link.",
     "Resolve earlier surname and an office or location in the personnel dossier before selecting an employer.",()),
    (10,354,"db63c974-6f8e-515b-8e4a-19d957ee66f0",M,I,"Lt. Ralph H. Hubbard; Ralph Hoyte, Ralph H and prewar work",
     "Ralph Hoyte Hubbard is a discovery lead, not an accepted match. The printed lieutenant grade is not tied to a unit, hometown or protected field, and first-initial comparisons do not resolve it.",
     "Find officer commission details and a dated attachment before choosing that or another Ralph H. Hubbard.",()),
    (12,354,"2cb7ff01-f0e6-5e0c-a22d-b4be6e445b9c",M,I,"Edwin J. Hubbell and Edwin Hubbell; U.S. Naval Reserve registers and prewar occupation",
     "The index note gives USNR, but it does not specify a date, assignment or commission. Search results yield other Hubbell initials or unrelated naval listings. Keep J. distinct from Edwin S.",
     "Look for the full middle name, rate or commission and first OSS assignment in original naval and OSS records.",()),
    (13,354,"d3db08c5-2254-582c-a651-21f17770f6d6",M,I,"Edwin S. Hubbell and Edwin Hubbell; civilian directories and wartime records",
     "The entry gives S., not J., and has no naval note. No consulted lead establishes which Edwin Hubbell appears in the filing or what his previous workplace was.",
     "Check the signed initial and personnel type before sharing evidence with another Box 354 Hubbell.",()),
    (16,354,"c19a75bd-6fb0-5c94-bf38-18dcb1294b5d",M,I,"SSgt Carl Huber and Carl Hubert; Army short-field and employment research",
     "The private numeric field points to an Army entry spelled Carl Hubert. There are also multiple Carl Huber Army names with other identifiers. Neither spelling correction nor occupation is warranted without original records.",
     "Compare the original card and OSS folder for a signed surname, grade and service path.",("army",)),
    (17,354,"42909a37-c74e-533c-aa4a-44a40bd79fe0",Q,I,"John Richard Huber, John R. Huber, Richard Huber; foreign-exchange research and wartime intelligence",
     "The University of Washington inventories the exact full name and catalogs economic and intelligence work dated 1941–45. A patent in a same-name engineer's name is not an identity bridge. The link to the short Richard Huber filing or a specific pre-OSS employer is not established.",
     "Compare UW accession 2956-002, boxes 8–9 and the two OSS folders for signed name, appointment and exact chronology.",("uw","patent")),
    (18,354,"4a8c8444-3ef0-55c9-8e3c-7309cf15d142",M,I,"Richard Huber and John Richard Huber; Stockholm wartime staff and prewar economics",
     "A historical account places an economist Richard Huber in the wartime Stockholm OSS office. The ungraded index entry does not link the shortened name to an appointment or to the adjacent John Richard Huber.",
     "Use the original Stockholm staff lists and both Box 354 folders to confirm or reject the possible alternate name.",("stockholm","uw")),
    (19,354,"63dc42f9-fc8e-561f-b52a-deb4da0c511f",U,R,"Alice M. Hubers and Alice Hubers/Huber; wartime employment and period directories",
     "Wartime and employer searches yield nearby surnames or split name matches, not a dated job tied to Alice M. Hubers. The terminal s is printed and not dropped.",
     "Find a departmental title, full middle name or locality from the original personnel file.",()),
    (22,354,"c40d89c3-2ec7-5f5a-8e51-042a24ac4989",M,I,"Joseph Hudak and Joseph C. Hudak; wartime units and civilian work",
     "Records for men of this name include a differently initialed wartime bomber officer and men from later cohorts. None supplies a second identity fact linking the uninitialed Box 354 filing.",
     "Determine full name, grade and location before comparing earlier occupations.",()),
    (26,355,"4f924820-bb64-52bc-a94f-bba40b03b42c",U,R,"Jack Hudgins, Jack Hudgens and Jack Huggins; service and civilian career",
     "Searches for the short name and spelling variants do not document an alias or pre-OSS occupation. Jack is retained as indexed, not expanded to John.",
     "Check an original signature and military or civilian staff record before expanding the name.",()),
    (27,355,"5644bdb3-d314-5622-b81a-caef39a5b20a",M,I,"Robert L. Hudgins and Hudgens; two Box 355 entries and dates",
     "The ungraded Hudgins filing does not have the field that links Hudgens to the Army entry. Spelling proximity and a shared box are insufficient to transfer the occupation or merge the two.",
     "Compare both folders for a dated title, a signed spelling or an explicit duplicate notation.",()),
    (28,355,"39aea61a-075f-5637-aacd-02d7f98556ab",M,I,"William H. Hudgins and Hudgens; OSS and WWII directories",
     "No matching wartime grade, place or unit emerged for the printed William H. The adjacent Hudgins and Hudgens names do not supply a shared identity or employer.",
     "Obtain a dated assignment and middle name before selecting a same-name wartime record.",()),
    (29,355,"9f4df857-1850-5b8c-9b56-3dbbefdcb169",M,I,"Alfred E. Hudson and Alfred Hudson; military or civilian occupational sources",
     "The short private field is not proof of an enlisted Army number. Same-surname wartime hits do not associate both names and the field with a pre-OSS job.",
     "Confirm what the short field records and seek an independent branch or locality clue.",()),
    (30,355,"6ca98e17-4fe5-5abe-9901-e032d31a187b",M,I,"Bradford B. Hudson, Bradford Hudson; named wartime employment and military service",
     "A birth-cohort-incompatible Bradford Hudson is not this wartime filing; shorter name matches provide no second identifier. No earlier role is established.",
     "Locate the full middle name, original grade or employer correspondence before assigning an identity.",()),
    (31,355,"80fe5223-77f0-5f67-9a20-e9acc1c8042f",M,I,"Charles F. Hudson and Charles Hudson; contemporary rosters and civilian role",
     "The common short name has no additional date, numeric field, or grade in the index. Neither F. nor proximity to the Charles T. filing establishes a specific earlier job.",
     "Find the middle name and a wartime posting for the F. filing; retain both Charles Hudson rows.",()),
    (32,355,"6164805c-5aea-5989-b053-5ecdf8139fb4",M,I,"Charles T. Hudson and Charles Hudson; Army protected comparison and prewar work",
     "No exact match to the seven-digit field was recovered in the reviewed surviving Army file. The adjacent Charles F. record does not establish a second name or assignment.",
     "Verify the protected field's type and dated service or civilian role in the original file.",("army",)),
    (36,355,"cdc30eac-2716-5eef-9205-4d873623f148",M,I,"James W. Hudson and James Hudson; wartime archives and prior occupation",
     "Other wartime James Hudson names do not reconcile the short private field or supply two independent identifiers. No occupation is carried across.",
     "Find the full middle name and a dated service identifier in the original jacket.",()),
    (38,355,"7afcf975-8a33-5f74-abbf-db8723bb0090",U,R,"Russell Hamm Hudson, Russell H. Hudson, Russell Ham Hudson; historical employment",
     "The full three-part name is explicit in the index, but the results split Hamm and Hudson among unrelated entries. A search alias is not a correction.",
     "Look for dated employment correspondence and treat Hamm as printed pending a signed variant.",()),
    (40,355,"8391d994-0f2a-556d-b488-b9396b6daab2",U,R,"Allyn G. Huebner, Hübner and Alan Huebner; wartime records and former occupation",
     "The indexed Allyn spelling is distinct. No reviewed dated wartime source identifies an assignment or an earlier employer; a name-only modern listing is not used.",
     "Check full name, initial and service assignment on the original dossier before selecting dated sources.",()),
    (42,355,"15caf861-b0af-5049-ab97-a6e906c7fef5",Q,T,"Donald G. Huefner and Donald Huefner; Navy, CIA and WWII chronology",
     "CIA records establish a later same-name intelligence career and a contemporary obituary reports wartime Naval Intelligence. Neither the date of the alleged OSS link nor its relationship to naval duty is resolved.",
     "Find the Naval Intelligence assignment orders and the original OSS filing, then date the sequence.",("huefner-cia","huefner-obit")),
    (45,355,"bfe135c9-5416-5cb0-a8a2-f062f9c28f0a",M,I,"John P. Huff and John Huff; wartime units and occupation",
     "Multiple Army candidates use the common name with different identifying fields. The bounded seven-digit comparison did not match this field in the surviving bulk file.",
     "Find original documented grade, middle name and earlier employer; do not assign same-name military records.",("army",)),
    (46,355,"2adf89d2-36dd-57c5-a027-471857ef9b94",M,I,"Louise T. Huff, Louise Huff and L. T. Huff; 1940–45 civilian employer and directories",
     "Earlier Louise Huff directory entries use other initials, and no contemporaneous source links T. to a dated job and the personnel filing.",
     "Find the full or earlier surname and wartime department before treating a city-directory entry as hers.",()),
)


def build():
    idx, army, _, _ = official()
    sources = [dict(idx,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 354–355",
                    locator="Printed p. 219, remaining first reviews"),
               dict(army,key=P+"army",access_date=DATE,
                    locator="ASNEF.FIN.DAT; targeted comparison of exact numeric seven-digit forms after accounting for padding")]
    materials = (
        ("uw","https://static.lib.uw.edu/static/public/specialcollections/findingaids/2956-002.pdf",
         "John Richard Huber papers, accession 2956-002","University of Washington Libraries",
         "University of Washington Libraries",None,"Container list, boxes 8–9, Germany files and wartime role",B),
        ("patent","https://patentimages.storage.googleapis.com/4c/79/41/1ecccc65169dbf/US2421620.pdf",
         "U.S. Patent 2,421,620","U.S. Patent Office","U.S. Patent Office","1947-06-03",
         "Inventor byline; no identity linkage to OSS or the economist",A),
        ("stockholm","https://revistaistorica.com/wp-content/uploads/2024/02/Revista_istorica_an01_1990_02_nr02.pdf",
         "Revista istorică, 1990, issue 2","Revista istorică","Revista istorică","1990",
         "Section on the OSS Stockholm office, Richard Huber described as an economist",C),
        ("huefner-cia","https://www.cia.gov/readingroom/docs/CIA%20AND%20THE%20ORIGINS%20OF%20THE%20BND%2C%201949-56%20%20%20VOL.%201_0001.pdf",
         "Forging an Intelligence Partnership: CIA and the Origins of the BND, 1949–56",
         "Central Intelligence Agency","CIA FOIA Electronic Reading Room",None,
         "Contents, item 37, Huefner memorandum; postwar context",A),
        ("huefner-obit","https://www.washingtonpost.com/archive/local/1999/04/26/obituaries/520fe9ca-0cf1-4846-86e7-102831338813/",
         "Obituaries, April 26, 1999: Donald G. Huefner","The Washington Post","The Washington Post","1999-04-26",
         "Career paragraph reports wartime Naval Intelligence; gives no pre-OSS appointment date",C),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in materials)
    people, attempts = [], []
    for row,box,pid,ident,status,query,notes,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=ident,identity_evidence=notes,research_status=status,
                           archival_review_priority="medium" if status==T else "high",manual_review_required=True,
                           next_action=action,**({"possible_duplicate_group":HUBER} if row in {17,18} else {})))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T02:38:00-05:00",completed_at=DATE+"T02:43:00-05:00",
                             query_text=f"Printed p. 219/{row}: {query}.",query_variant_type="page219_individual_search_and_handoff",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=notes+(" Consulted: "+", ".join(P+r for r in refs)+"." if refs else ""),
                             rejection_reasons=notes,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 219 closing reviewer",
                sources=sources,person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    data = build()
    EvidenceBundle.model_validate(data)
    OUTPUT.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
