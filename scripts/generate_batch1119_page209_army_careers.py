"""Replay page 209's protected comparisons and sourced earlier affiliations."""

import csv
import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import A, ROOT, source
from scripts.generate_batch1114_page204_opening import B, C, DATE
from scripts.generate_batch1115_page205_army import EXACT, OBSERVATION

P = "b1119-p209-army-careers-"
VERSION = P + "v1"
OUTPUT = ROOT / "research/evidence-page209-army-careers_batch-1119_2026-11-29.json"
DECISIONS = ROOT / "research/army_review_decisions_2026-11-29_batch1119_page209_army_careers.csv"
HIRAKAWA = "49c6919a-ebae-530d-9889-e49b6d5db622"
GRANDVAL = "1686d97d-b81d-5629-b738-c3c259c3258d"
ERWIN = "89704470-038a-5d54-8d9a-15fa727c15f1"
ERWIN_ALT = "092a9e55-8619-588d-9e59-7dde910e2f7f"
HIPP = "2e3cadf2-69e6-5b13-a2ea-e88df3ee1f7b"

ROWS = """3|97833440-6d9a-54f3-a5ee-5e56d94e5bf0|Howard H. Hines|f10a01b2-f0b6-5bfa-a4f3-38bc56b41b2a|1943-02-08|992||
4|6ab23616-b60b-51df-b91e-06311dc01162|Joe D. Hines|55bce802-d45a-55cc-b701-752e0a049726|1945-11-10|590||
10|63df6ded-752a-5268-8e5e-c8ab6d8d6622|Edward L. Hinton|383a5d3b-3fa9-5e4a-a0f2-3c798ff9211d|1943-01-14|316|172, 3-16|Farm hand on a general farm
12|2e3cadf2-69e6-5b13-a2ea-e88df3ee1f7b|Paul P. Hipp|a7e837aa-7f0e-5fd2-9677-eb68a83cf158|1942-11-25|649||
17|89704470-038a-5d54-8d9a-15fa727c15f1|Erwin E. Hirchberg Jr.|8bf80f29-f1f3-53d1-a1e7-a677de08e97b|1943-07-24|992||
22|a897cb2c-20df-5b3c-a21d-856bcd8e4f50|Sigmund Hirsch|7f96300a-1031-5aac-afaa-c9ae3520943b|1943-08-28|103|171, 1-03|Checker
23|cb26a929-9632-5b16-95a1-61cd35e0712c|Sol. S. Hirsch|45c96866-fcd9-573e-ae68-c25e1924b678|1943-03-06|006|170, 0-06|Author, editor, or reporter
27|2ad06037-49a7-5fa6-8717-aa842f7e808f|Herbet H. Hirschl|a7ebacbb-1a33-5d74-8e28-7bab7c8cb7a2|1942-11-25|185||"""

BOUNDARIES = {
    3: "The verified student-code instructions are later than this February 1943 entry. Code 992 is not interpreted or linked to any school.",
    4: "The matching entry is from November 1945, after OSS was dissolved. Its civilian code is not assigned as a pre-OSS occupation.",
    12: "The comparator agrees with Hipp, but another OSS row in Box 606 shares the protected value and reads Paul P. Pipp. Neither a merge nor civilian occupation attribution is made until the two jackets can be compared.",
    17: "The Army row spells the name Erwin E. Hirschberg Jr., matching the adjacent unnumbered Box 336 line. The protected comparison favors a connection, but it cannot decide which filing represents the Army entry or whether both do. Later patent records do not resolve the jackets.",
    27: "The protected comparison has Herbert without the middle initial, while the index reads Herbet H. No independent service record resolves both differences; keep the variant as a candidate and withhold the sales code.",
}
HIRA_ID = ("The wartime Army school roster repeats both the exact name and protected index field. The roster's "
           "Harriet form and the veterans' registry connect that variant to Hisako. Hayashi independently names her as an OSS recruit.")
GRAND_ID = ("The index's components Hirsch, Ollendorf and Yves, with French colonel notation, agree with the French "
            "military finding aid for Gilbert Yves Edmond Hirsch-Ollendorff and the Ordre de la Libération's biography of Colonel Gilbert Grandval.")

MATERIALS = (
    ("hirakawa-school","https://storage.googleapis.com/mnhs-finding-aids-public/library/findaids/01314/pdfa/01314-00024.pdf",
     "Fort Snelling Language School records, 1944–1945","Military Intelligence Service Language School",
     "Minnesota Historical Society",None,"October 1945 WAC roster, Hisako Hirakawa; school newsletter printed Harriet; protected data withheld",A),
    ("hirakawa-registry","https://www.javadc.org/MISLS%20Registry%2002-02-03.pdf",
     "Military Intelligence Service Language School Registry, 1941–46",None,"Japanese American Veterans Association",
     None,"Record 1243, Harriet (Hisako) Hirakawa; names and grade only",B),
    ("hirakawa-contemporary","https://pacificcitizen.org/wp-content/uploads/archives-menu/Vol.022_%2304_Jan_26_1946.pdf",
     "Pacific Citizen, January 26, 1946","Pacific Citizen","Pacific Citizen", "1946-01-26",
     "Photograph caption naming Hisako Hirakawa among the women trained at Fort Snelling; no OSS start date",C),
    ("grandval-archive","https://museedelaresistanceenligne.org/musee/doc/pdf/ressource_source/196.pdf",
     "Répertoire des dossiers individuels des réseaux de la Résistance","Service historique de la défense",
     "Musée de la Résistance en ligne",None,"GR 28 P 4 296/7, also GR 16 P 267798; Gilbert Yves Edmond Hirsch-Ollendorff",A),
    ("grandval-ordre","https://www.ordredelaliberation.fr/fr/compagnons/gilbert-grandval",
     "Gilbert Grandval","Ordre de la Libération","Musée de l’Ordre de la Libération",None,
     "Biographie; name, early career, commercial role, and mobilization in 1939",B),
    ("grandval-monde","https://www.lemonde.fr/archives/article/1962/05/18/m-gilbert-grandval_2349163_1819218.html",
     "M. Gilbert Grandval","Le Monde","Le Monde","1962-05-18","Opening biographical paragraph; role and 1939 mobilization",C),
    ("erwin-patent","https://patentimages.storage.googleapis.com/e8/3b/5a/9f2fea2955e026/US3407023.pdf",
     "U.S. Patent 3,407,023","United States Patent Office","United States Patent Office","1968",
     "Title page lists Erwin E. Hirschberg; doesn't identify the OSS filing, prove the suffix or establish prewar employment",A),
    ("pipp-namesake","https://www.airzoo.org/mahof","Michigan Aviation Hall of Fame",None,"Air Zoo",
     None,"Edwin G. Pipp entry; different names, not a basis to assign journalism employment",B),
    ("sol-weather","https://nwafiles.nwas.org/newsletters/pdf/news_apr2013.pdf","National Weather Association Newsletter, April 2013",
     "National Weather Association","National Weather Association","2013-04",
     "Sol Hirsch meteorological career note, lacking an independent bridge to the precise OSS identity",B),
    ("sigmund-school","https://www.bsbwlibrary.org/wp-content/uploads/2021/09/1929-Yearbook.pdf","1929 yearbook",
     None,"Library digital yearbook collection","1929","Class of 1927 notes, same-name University of Alabama student; identity not established",C),
)


def build():
    sources = [dict(s,key=P+k,access_date=DATE) for s,k in zip(official(),("index","army","tech","codes"),strict=True)]
    sources[0].update(archival_identifier="RG 226, Entry A1-224, Boxes 335–337",locator="Printed p. 209; protected fields omitted")
    sources[1]["locator"] = "ASNEF.FIN.DAT; protected comparison and date observations for p. 209"
    sources[3]["locator"] = "Physical pp. 170–172; civilian occupation categories"
    sources.extend(dict(source(P+k,url,title,author,repo,date,loc,q),access_date=DATE)
                   for k,url,title,author,repo,date,loc,q in MATERIALS)
    sources.append(dict(source(P+"hayashi","https://www.konan-u.ac.jp/souken/wp-content/uploads/2015/02/c862d92851678fdb21da1dbafe00cdc9.pdf",
                               "Asian American Mata Hari: Gender, Race, and the OSS during World War II","Brian Masaru Hayashi",
                               "Konan University Institute","2018-02-23","Printed p. 65, recruitment of five named women from the WAAC Third Training Center",C),
                        access_date=DATE,archival_identifier="Konan University Institute monograph series 131, ISSN 2433-5851, p. 65"))
    organizations = [
        dict(key=P+"waac",organization_id="13cb93ac-0a5a-5267-8bc3-4a0c36294476",canonical_name="Women's Army Auxiliary Corps",
             historical_name="Women's Army Auxiliary Corps",aliases=["WAAC"],organization_type="military service component",
             sector="military",city="Fort Oglethorpe",state_or_region="Georgia",country="United States",
             normalization_notes="Existing canonical organization reused. The source specifically identifies the Third Training Center at Fort Oglethorpe."),
        dict(key=P+"french-air",canonical_name="French Air Force",historical_name="Armée de l’air",
             aliases=["Armée de l'Air"],organization_type="military service",sector="military",country="France"),
        dict(key=P+"condorcet",canonical_name="Lycée Condorcet",historical_name="Lycée Condorcet",
             organization_type="secondary school",sector="academia_and_research",city="Paris",country="France"),
    ]
    people,attempts,affs,claims,decisions = [],[],[],[],[]

    def ref(k,loc=None,how="context_only"):
        return dict(source_key=P+k,locator_override=loc,support_type=how)

    def ix(row):
        return ref("index",f"Printed p. 209/{row}, Box {335 if row<=8 else 336 if row<=33 else 337}")

    def review(row,pid,name,status,who,identity,note,sources,step,**extra):
        action=f"Review Box {335 if row<=8 else 336 if row<=33 else 337}. {step}"
        people.append(dict(person_id=pid,identity_status=who,identity_evidence=identity,research_status=status,
                           manual_review_required=True,archival_review_priority="medium" if status=="occupation_only_found" else "high",
                           next_action=action,**extra))
        labels=", ".join(r["source_key"].removeprefix(P) for r in sources)
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",
                             query_text=f'Printed p. 209/{row}: "{name}"; reviewed {labels}.',
                             query_variant_type="page209_army_and_prior_affiliation",attempt_number=1,
                             started_at=DATE+"T22:24:24-05:00",completed_at=DATE+"T22:27:30-05:00",
                             outcome="source_reviewed",sources_reviewed=len(sources),research_notes=note,next_action=action,
                             research_agent_version=VERSION))

    def claim(k,pid,kind,statement,note,identity,timing,refs,q=A,confidence="high",pub="publish_qualified",link=None):
        claims.append(dict(key=P+k,person_id=pid,claim_type=kind,claim_text=statement,affiliation_key=link,
                           evidence_paraphrase=note,identity_match_assessment=identity,temporal_assessment=timing,
                           source_quality=q,claim_confidence=confidence,publication_status=pub,match_notes=identity,sources=refs))

    def role(k,pid,org,as_found,title,relation,date,precision,basis,who,identity,statement,note,refs,q=B,pub="published",**extra):
        link=P+k
        immediate=basis=="explicit_immediate"
        affs.append(dict(key=link,person_id=pid,organization_key=P+org if org else None,organization_name_as_found=as_found,
                         role_title=title,relationship_type=relation,start_date=date,date_precision=precision,
                         pre_oss_temporal_basis=basis,immediate_pre_oss=immediate,identity_confidence=who,claim_confidence="high",
                         publication_status=pub,source_quality=q,research_notes=note,**extra))
        claim(k+"-claim",pid,"immediate_pre_oss_affiliation" if immediate else "other_pre_oss_affiliation",
              statement,note,identity,note,refs,q,pub=pub,link=link)

    for item in ROWS.splitlines():
        row,pid,name,cid,date,code,loc,occ=item.split("|")
        row=int(row)
        disputed=row in (12,17,27)
        identity=BOUNDARIES[row] if disputed else EXACT
        note=BOUNDARIES.get(row,"The category does not identify a workplace, employer, specific job title or appointment chronology. " + OBSERVATION)
        if row==22:
            note+=" A same-name school notice does not independently identify this Army entrant."
        if row==23:
            note+=" The weather-career notice lacks a second corroborating wartime identifier; no meteorological post is assigned."
        refs=[ix(row),ref("army",f"Protected comparison; Army entry dated {date}","context_only" if disputed else "supports"),ref("tech")]
        extras={12:"pipp-namesake",17:"erwin-patent",22:"sigmund-school",23:"sol-weather"}
        if row in extras: refs.append(ref(extras[row]))
        if occ:
            refs.append(ref("codes",f"Physical p. {loc}; code {code}","supports"))
        status="occupation_only_found" if occ else "needs_identity_review" if disputed else "requires_archival_review"
        review(row,pid,name,status,"ambiguous" if disputed else "high_confidence",identity,note,refs,
               "Check original appointment dates and neighboring filings before assigning any civilian employer or pre-OSS unit.")
        decisions.append((cid,"plausible" if disputed else "accepted",identity if disputed else f"{identity} {note}"))
        if row==12:
            decisions.append(("6d210ddc-5fd1-5b8c-9fcd-4346fdb72bf7","conflicting",BOUNDARIES[row]))
        if not occ:
            claim(f"held-{row}",pid,"identity","The protected Army comparison does not establish a pre-OSS occupation.",
                  note,identity,"No civilian tenure or prior assignment established.",refs,confidence="medium" if disputed else "high")
            continue
        link=P+f"occupation-{row}"
        affs.append(dict(key=link,person_id=pid,role_title=occ,occupation=occ,relationship_type="unknown",
                         start_date=date,end_date=date,date_precision="Single dated Army-entry observation only",
                         pre_oss_temporal_basis="temporal_relation_uncertain",identity_confidence="high_confidence",
                         claim_confidence="high",publication_status="publish_qualified",source_quality=A,research_notes=note))
        claim(f"occupation-claim-{row}",pid,"occupation",f"The Army entry of {date} records the civilian category: {occ}.",
              note,identity,OBSERVATION,refs,link=link)

    erefs=[ref("index","Printed p. 209/17 and 24, Box 336"),ref("army","Protected match belongs to row 17 field; surname agrees with row 24"),ref("erwin-patent")]
    review(24,ERWIN_ALT,"Erwin E. Hirschberg Jr. / Erwin E. Hirchberg Jr.","needs_identity_review","ambiguous",BOUNDARIES[17],
           "The filing lacks an independent protected field. Keep both spellings and both filings; the patent is postwar and does not resolve them.",
           erefs,"Compare the two jackets for explicit cross-reference or evidence of distinct people.")

    hrefs=[ix(15),ref("hayashi","Printed p. 65, paragraph naming Hisako Hirakawa", "supports"),
           ref("hirakawa-school","October 1945 WAC roster, exact name and protected index field","supports"),
           ref("hirakawa-registry"),ref("hirakawa-contemporary")]
    hnote=("Hayashi explicitly names her among OSS recruits taken from the WAAC Third Training Center. "
           "The later Fort Snelling record confirms identity, not the date of first OSS service or an earlier civilian employer.")
    review(15,HIRAKAWA,"Hisako Hirakawa / Harriet Hirakawa","requires_archival_review","confirmed",HIRA_ID,hnote,hrefs,
           "Locate a dated order or personnel jacket and establish civilian work separately.",name_variants=["Harriet Hirakawa"],
           personnel_category="enlisted_army_personnel",commissioned_officer=False)
    role("hirakawa-waac",HIRAKAWA,"waac","WAAC’s Third Training Center at Fort Oglethorpe",
         "Private; Third Training Center","military_assignment",None,"Explicit source sequence; individual dates unknown",
         "explicit_immediate","confirmed",HIRA_ID,
         "Hisako Hirakawa was recruited into OSS from the Women's Army Auxiliary Corps' Third Training Center at Fort Oglethorpe.",
         hnote,hrefs,C,city="Fort Oglethorpe",state_or_region="Georgia",country="United States")

    grefs=[ix(20),ref("grandval-archive",how="supports"),ref("grandval-ordre",how="supports"),ref("grandval-monde",how="supports")]
    gnote=("The Ordre biography names a chemical-products subsidiary of Phosphates de Constantine, not the subsidiary's legal name. "
           "Le Monde says he was directing a chemical company when mobilized in 1939. Neither source identifies a transfer to OSS.")
    review(20,GRANDVAL,"Ollendorf Yves Hirsch / Gilbert Hirsch-Ollendorff / Gilbert Grandval","occupation_only_found",
           "high_confidence",GRAND_ID,gnote,grefs,
           "Look for the subsidiary's exact name in French company records and establish the relationship between his French service and this OSS filing.",
           name_variants=["Gilbert Hirsch-Ollendorff","Gilbert Yves Edmond Hirsch-Ollendorff","Gilbert Grandval"],
           personnel_category="foreign_or_allied_military_personnel",commissioned_officer=True,allied_or_foreign_personnel=True)
    role("grandval-chemicals",GRANDVAL,None,"Unnamed chemical-products subsidiary of Phosphates de Constantine",
         "Commercial director","employment",None,"Role began at age 23; held at 1939 mobilization; final end unclear",
         "documented_prewar","high_confidence",GRAND_ID,
         "Before the war, Gilbert Hirsch-Ollendorff worked as commercial director of a chemical-products subsidiary.",
         gnote,grefs,B,employer_name_status="unnamed",occupation="Commercial director",country="France")
    role("grandval-air-force",GRANDVAL,"french-air","armée de l’air","Second lieutenant and pilot","military_assignment",
         "1939","Year of mobilization only","documented_prewar","high_confidence",GRAND_ID,
         "Gilbert Hirsch-Ollendorff was mobilized in 1939 as a second lieutenant and pilot in the French Air Force.",
         "The French sources document initial wartime mobilization, not the final role preceding contact with OSS.",
         grefs,B,country="France")
    role("grandval-school",GRANDVAL,"condorcet","lycée Condorcet","Student","student",None,
         "Schooling before the first commercial directorship; exact dates unknown","documented_prewar","high_confidence",GRAND_ID,
         "Gilbert Hirsch-Ollendorff attended the Lycée Condorcet in Paris before taking up the commercial director role.",
         "The official biography states attendance, not a job at the school.",grefs,B,city="Paris",country="France")
    return dict(bundle_version=VERSION,reviewer="Before OSS page 209 Army and career reviewer",sources=sources,organizations=organizations,
                person_updates=people,research_attempts=attempts,affiliations=affs,claims=claims),decisions


if __name__ == "__main__":
    bundle,decisions=build()
    EvidenceBundle.model_validate(bundle)
    OUTPUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    with DECISIONS.open("w",encoding="utf-8",newline="") as stream:
        writer=csv.writer(stream,lineterminator="\n")
        writer.writerow(("target_type","target_id","decision","rationale","reviewer","decision_version"))
        writer.writerows(("candidate_match",cid,state,note,bundle["reviewer"],VERSION) for cid,state,note in decisions)
