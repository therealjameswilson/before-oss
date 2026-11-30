"""Replay case-specific first reviews for the remaining printed page 229 rows."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1139-p229-closing-"
OUTPUT = ROOT / "research/evidence-page229-closing_batch-1139_2026-11-30.json"
U, M, Q = "unresolved", "ambiguous", "probable"
I, R = "needs_identity_review", "requires_archival_review"

# Row, box, person, epistemic status, actual search, result and individualized next step.
ROWS = (
    (1,370,"779dc2ed-ac9b-5cf7-aa25-c4744f601450",U,R,
     "Louise Janendo; wartime civilian work, local newspapers, public archives and obituaries",
     "Later same-surname local-school and obituary results do not establish this person's work or a wartime appointment.",
     "Read the signed name and locality, then seek a period civilian personnel form or local directory.",()),
    (2,370,"68749234-6177-5807-9e48-34a3a8d41984",M,I,
     "Helen H Janeway and Helen Janeway; historical directories, civilian wartime work and OSS",
     "The earlier directory and other namesake results do not match the printed initial with a dated WWII role. No address is retained.",
     "Recover the full H. expansion and an intake office or period locality before choosing among name matches.",()),
    (6,370,"224aea64-946b-548c-a37e-d8b06690d165",M,I,
     "George Janik, Georges Janik; French archival resistance and BCRA files; alternate-name candidate Czeslaw Janik",
     "A Resistance source documents a Czeslaw Janik who used Georges Michel, not George Janik. The first name of the pseudonym and the surname cannot be recombined as proof of identity. French is printed, but no unit or dated predecessor is established.",
     "Obtain the signed name, dated French service details and evidence of any alias from the original file; compare only then with French archival records.",("janik",)),
    (8,370,"65b4f054-a0d2-5f1b-9d89-29a67650fa72",U,R,
     "Adelaide C Jankel, Adelaide Jankel; earlier work, historical newspapers, wartime institutional records",
     "Surname indexes and modern genealogy results do not independently corroborate the printed full name or a period employer. No spelling correction is made.",
     "Find the signed surname and full middle name, then check a dated office or prior workplace.",()),
    (9,370,"841af477-a2e3-5242-a88b-524f5eb8ffcf",M,I,
     "Harry Jankowitz; 1940 occupation, trade and city directories, wartime government work and OSS",
     "The 1953 directory lead is too late to establish a pre-OSS role; no verified dated wartime record bridges the name.",
     "Read the original recruiting form for identity discriminators and search a prewar directory or earlier personnel form.",()),
    (11,370,"1f5163ce-d50f-560c-81f3-f0275f17ea30",M,I,
     "Henri Jannes, Henri Jannès; French defense archive and Resistance searches, telecommunications namesake",
     "The printed French marker is not a dated service assignment. Later telecommunications references use an accented name but do not identify the indexed wartime filing or his earlier employer.",
     "Obtain the signed spelling and date or French registration, then compare the relevant ministry, military or civil files.",()),
    (12,370,"08aa417d-8160-53bc-aee7-89e87d51b1b2",M,I,
     "Helen James Janney, Helen J Janney, Helen Janney; wartime civilian work, historical newspapers and namesake checks",
     "Shorter-name biographies do not verify the middle name James, this filing and a dated employer. James is not characterized as a maiden name.",
     "Get the signed name and a dated appointment or workplace; verify the order and use of the names before comparison.",()),
    (13,370,"fdf84b3a-6025-5204-808f-cd19a4801138",M,I,
     "Second Lieutenant Walter C Janney; wartime appointment, service rosters, earlier work",
     "Shorter roster names do not establish both the C. initial and service field. The six-character field is not treated as an enlisted Army serial.",
     "Check the field label and confirm the branch, full middle name and dated commission before assigning any assignment.",()),
    (14,370,"4ea8092a-6719-548d-949a-7bf0ced90b26",U,R,
     "Alf D Jannson, Alf D Jansson and Alf Jannson; historical employment and Scandinavian service discovery",
     "Alternative spellings are plausible search forms only; no result establishes a signed equivalent and dated prior role.",
     "Read the signed surname and original language or place, then match a historical school or employer record.",()),
    (15,370,"a478d6f0-5afc-5bb2-8f6c-f7cdb5951cf2",M,I,
     "Milo Janovic, Milo Janović, Milo Janovich; wartime OSS and earlier US occupation, railroad-record discovery",
     "Shorter forms and railway-record search leads do not supply an independent identity bridge or a dated earlier job for this filing.",
     "Verify the spelling and historical locality in the original file, then check recruitment and local employment sources.",()),
    (17,370,"37fab8c0-5309-5801-8db6-928d3e9b39ba",M,I,
     "Hugh M Jansen, Hugh Jansen; WWII Army/Naval and occupational discovery",
     "Cemetery or roster matches without the full middle name and a period posting are insufficient. The row does not establish a branch.",
     "Find the signed middle name and an independent branch or recruiting location before comparing candidate service and employers.",()),
    (18,370,"32fedae9-34e5-511d-ad7f-f08048e87448",M,I,
     "Robert J Jantzen, Robert Jantzen; wartime service and civilian employment searches",
     "The name resembles unrelated service and commercial search results. Jantzen in a company name is not evidence of employment, and no identified employer is tied to this filing.",
     "Obtain the full signed name and recruiting office or discharge data, then compare an original period employment record.",()),
    (19,370,"689faadf-a485-56da-858e-e96d45539f17",U,R,
     "Catharina, Katharina, Katarina and Catarina Japiske; exact-name archival and wartime variants",
     "No reviewed item verifies the spelling against a dated wartime or civil record. Unrelated later namesakes are excluded.",
     "Check the actual file for signed spelling, alias or transliteration and period nationality or locality.",()),
    (21,370,"8370cf50-2c75-5607-afe7-47bf7202ce37",M,I,
     "Major Rupert H Jardine and Rupert Jardine; British Gazette, service and official archival searches",
     "The original prints British. The Gazette's Andrew Rupert John Buchanan-Jardine does not corroborate the indexed name or H. initial; his unit is not transferred.",
     "Seek a signed British commission, full middle name and parent force or wartime posting for the indexed major.",("gazette",)),
    (25,370,"b7208dec-8505-5dcb-be02-f33315c9ea58",M,I,
     "Mary F Jarrett and Mary Jarrett; 1940s government work, published directories and archival searches",
     "The exact-initial discoveries do not link a dated office to this same-name filing. Longer biographies without an OSS bridge cannot supply earlier employment.",
     "Read the signed full middle name and recruiting office, then check a period civil-service or occupational record.",()),
    (27,371,"ed2d79d2-b5c7-510b-ba37-04001576270f",U,R,
     "Paul R Jarvels and Paul Jarvels; wartime service and prewar occupation, institutional discovery",
     "The indexed name and R. initial are not substantiated in a dated historical source from the accessible review. Similar Jarvis/Jarv- results are not variants without evidence.",
     "Verify the full signed surname and locality before adding search variants or a workplace.",()),
    (28,371,"96f082fa-0db6-5684-87a6-6181086d52b1",U,R,
     "Lois Roberta Jarvis and Lois R Jarvis; period work, archives and government discovery",
     "No reviewed item links the full middle name to a wartime workplace. Shorter-name directories and modern people results are not historical evidence.",
     "Read the full signed name and recruiting date; search a dated institutional record in that locality.",()),
    (34,371,"ea96f72f-65bf-580c-99bd-9d27dbf748af",M,I,
     "Steven Javaras and Stephen Javaras; wartime service, Goodfellow papers and archival occupational discovery",
     "The later biography describes a different chronology and no direct wartime identity bridge was located in the reviewed sources. The alternative spelling is not a correction.",
     "Check the signed first name, period birth year or recruiting record and earliest dated work statement.",("hoover",)),
    (35,371,"543577ad-a665-5983-9a32-9aa89ac42cae",M,I,
     "John W Jaycox and John Jaycox; WWII civilian role, period Army and radio discovery",
     "The short protected field was not padded as an enlisted serial. Several name-only memorial findings lack a signed identity and earlier occupational dates.",
     "Establish field type, middle name and an additional period identifier from the file before using namesake documents.",()),
    (38,371,"05ba5a28-6f04-59b8-9423-2af4dd393b1c",M,I,
     "James S Jeffers and James Jeffers; WWII enlistment, optional padded comparison and civilian work",
     "The optional seven-digit padding returned no match. Broad military namesakes do not independently link the S. initial and the original field.",
     "Verify whether this is an officer, civilian or other field type, and look for a dated posting and full signed name.",("army",)),
    (39,371,"e87edb29-15db-5501-a102-3ad2b72dc202",Q,I,
     "Loy L Jeffers, Loy Jeffers; WWII military/employer discovery, separately labeled optional seven-digit padding",
     "A comparison made by adding a leading zero found a name-aligned Army entry dated November 20, 1942. This is not an exact field match, and no independent signed document bridges the original short field. No civilian category is accepted.",
     "Obtain original field type and full signed name from Box 371; compare with a dated wartime Army document without changing the printed field.",("army",)),
    (40,371,"2c51ae91-5916-5c65-94a6-ab7751d99b80",M,I,
     "Henry L Jeffery and Henry L Jeffry; exact Army field search, historical civilian work and military discovery",
     "No exact Army field match. The separate Jeffry spelling has no printed field and is not merged based on initials or spelling resemblance.",
     "Inspect both Box 371 files for signatures and independent dates or posting; do not copy an employment record between them.",("army",)),
    (41,371,"4d65484d-bb74-5f07-8a83-db494c0b01f4",M,I,
     "Captain Lee Jeffreys and Lee Jeffreys; service and prewar occupation, later finance-record check",
     "The later securities bulletin supplies a name lead, not a wartime grade, dated officer appointment, or earlier employer. Captain alone does not fix the branch.",
     "Obtain the captain's dated commission and full signed name, then compare a period civilian occupation.",("sec",)),
    (42,371,"514a54e1-17b9-5875-b965-bdce92d7d2d2",M,I,
     "James G Jeffries and James Jeffries; exact Army crosswalk, wartime enlistment lists and earlier work",
     "No exact Army field hit. Enlistment discoveries with different or missing middle initials do not verify this James G. Jeffries.",
     "Read the original field and complete middle name and confirm the branch before assigning a military or civilian role.",("army",)),
    (43,371,"64c95dfa-6251-503a-bc9a-44e9d533f3ca",M,I,
     "Lieutenant Colonel John M Jeffries; wartime officer and commando rosters, OSS officer records, and employment discovery",
     "Related spellings and roster names provide no joined John M., rank, and original protected field. The short field is not treated as an enlisted serial.",
     "Verify the original commission, service and signed middle name, then trace the dated earlier unit or employer.",()),
    (44,371,"7b6758d8-373c-5295-9be2-bbef06c139c5",M,I,
     "Henry L Jeffry and Henry L Jeffery; archival and WWII work discovery, compare distinct index filing",
     "The nearby Jeffery row has a different surname spelling and a field absent from this entry. Later obituaries and local notices do not establish a shared wartime identity.",
     "Compare signed covers and dated recruiting or work evidence before linking either filing, preserving both printed rows.",()),
    (46,371,"4d354092-1748-539f-aacc-14fdb120c451",M,I,
     "Donna M Jelinkek, Donna Jelinkek and Donna M Jelinek; wartime work and historical directories",
     "The original reads Jelinkek. Similar Jelinek names are only discovery aliases and no reviewed older source corroborates the M. initial plus a wartime office.",
     "Read the signature and historical locality, then verify whether any shorter spelling was used and search for an earlier civilian role.",()),
)


def build():
    index, army, _, _ = official()
    sources = [
        dict(index,key=P+"index",access_date=DATE,archival_identifier="RG 226, Entry A1-224, Boxes 370–371",
             locator="Printed p. 229, individual row and box"),
        dict(army,key=P+"army",access_date=DATE,locator="Pinned ASNEF.FIN.DAT; exact comparisons and separately recorded optional shorter-field leads"),
    ]
    docs = (
        ("janik","https://mvr.asso.fr/janik/","Janik, Czeslaw",None,"Mémoire Vive de la Résistance",None,
         "Alias and identity sections; different given name and documented pseudonym, candidate only",B),
        ("gazette","https://www.thegazette.co.uk/London/issue/36961/supplement/1173",
         "Supplement to The London Gazette, March 1, 1945",None,"The London Gazette","1945-03-01",
         "Printed p. 1173, different full name Andrew Rupert John Buchanan-Jardine",A),
        ("hoover","https://digitalcollections.hoover.org/internal/media/dispatcher/331573/full",
         "Goodfellow papers: declassified material",None,"Hoover Institution Library & Archives",None,
         "Discovery comparison only; no verified Steven Javaras affiliation",B),
        ("sec","https://www.sec.gov/news/digest/1971/dig071971.pdf",
         "SEC News Digest, July 19, 1971",None,"U.S. Securities and Exchange Commission","1971-07-19",
         "Postwar name-search result; not a WWII employment record",A),
    )
    sources.extend(dict(source(P+k,u,t,a,r,d,l,q),access_date=DATE) for k,u,t,a,r,d,l,q in docs)
    people, attempts = [], []
    for row,box,pid,identity,status,query,note,step,refs in ROWS:
        action = f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status=identity,identity_evidence=note,research_status=status,
                           next_action=action,manual_review_required=True,archival_review_priority="high"))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             attempt_number=1,started_at=DATE+"T05:42:00-05:00",completed_at=DATE+"T05:50:00-05:00",
                             query_text=f"Printed p. 229/{row}: {query}.",query_variant_type="page229_individual_case_review",
                             outcome="source_reviewed" if refs else "no_result",sources_reviewed=1+len(refs),
                             research_notes=note+(" Consulted: "+", ".join(P+s for s in refs)+"." if refs else ""),
                             rejection_reasons=note,next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS page 229 closing reviewer",sources=sources,
                person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
