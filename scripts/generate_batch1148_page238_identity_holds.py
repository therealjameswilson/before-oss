"""Preserve dated leads and explicit rejections for four further page 238 cases."""

import json

from oss_research.evidence import EvidenceBundle
from scripts.generate_batch1061_bundle import sources as official
from scripts.generate_batch1064_opening_bundle import B, ROOT, source
from scripts.generate_batch1138_page228_army import C, DATE

P = "b1148-page238-held-"
OUT = ROOT / "research/evidence-page238-identity-holds_batch-1148_2026-11-30.json"
ROWS = (
    (5,386,"c5cd263d-b26b-5370-ad58-7696c2c41a53",
     "Kurt Juhn; Juhn, Kurt; publishing, European émigré inventories and OSS identity discovery",
     "The Dortmund archive identifies a 1944 New York publication by a Kurt Juhn in the papers of Deutsche Blätter. "
     "That is evidence of authorship for the writer, not of his employer or a verified link to this OSS filing. "
     "A separate exile theater reference names Erich Juhn and cannot be transferred to Kurt.",
     "Use the original signed name and intake to establish whether the writer is the filed person; examine the contemporary books and contracts only after that bridge.",
     ("dortmund","vienna")),
    (22,386,"6f346188-0085-54c5-ac56-796d8863e0fd",
     "Tvonimir Jurisic; Tvonimir Jurišić; Zvonimir Jurisic as a comparison, not a correction; wartime Yugoslav archival discovery",
     "The rendered index gives Tvonimir, not Zvonimir, on this row. The adjacent filing is a plausible variant but not a confirmed alias or duplicate. "
     "No signed name, dated appointment or a separate work record matched the Tvonimir spelling.",
     "Read both signed folders in Box 386 to compare name, nationality if explicitly recorded, and a dated appointment or workplace.",()),
    (23,386,"781fd0e0-f08c-514d-ad72-8233149cfa17",
     "Zvonimir Jurisic; Zvonimir Jurišić; Tvonimir separately; Yugoslav military references, period work searches and wartime roster finding aids",
     "Zvonimir is legible on this row and not silently substituted for the prior entry. The army-history discovery result did not give a verified exact line and the name leads "
     "do not link the same person, dates or employer to this filing. General wartime events in the region are not person-level evidence.",
     "Compare the individual folders and original signed names, then seek a dated independent military or civilian record before resolving any possible duplicate.",()),
    (46,387,"b0f4240b-f65e-5471-a8c9-5ce82135d80c",
     "Morton C. Kahn; Morton Charles Kahn; Cornell Medical College, institutional catalog and wartime official discovery",
     "The Marine Biological Laboratory's institutional index associates the same initialed name with Cornell University Medical College. "
     "It does not itself date employment or bridge the individual to the unnumbered OSS entry. Bibliographic overlaps and unverified wartime "
     "references are insufficient to assign the faculty position or infer the war-time role.",
     "Verify the C. expansion and a wartime appointment/transfer from Box 387 before assigning the Cornell lead; obtain the dated faculty directory entry.",
     ("mbl",)),
)


def build():
    docs=[
        dict(official()[0],key=P+"index",archival_identifier="RG 226, Entry A1-224, Boxes 386–387",
             locator="Printed p. 238; original names, adjacent lines, grade and box fields"),
        source(P+"dortmund","https://www.dortmund.de/dortmund/projekte/rathaus/verwaltung/institut-fuer-zeitungsforschung/dokumente/findbuecher-kleinere-nachlaesse/deutsche_blaetter_findbuch.pdf#page=15",
               "Nachlass Deutsche Blätter (Chile)","Institut für Zeitungsforschung, Dortmund","City of Dortmund",None,
               "PDF image 15, Friedrich Krause correspondence enclosure on Juhn's 1944 book; authorship lead only",B),
        source(P+"vienna","https://www.literaturhaus-wien.at/review/from-vienna/",
               "From Vienna","Literaturhaus Wien","Literaturhaus Wien",None,"Exile theater review names Erich Juhn, not the indexed Kurt",C),
        source(P+"mbl","https://history.archives.mbl.edu/people-and-courses/institution/cornell-university-medical-college",
               "Cornell University Medical College","Marine Biological Laboratory Archives","History of the Marine Biological Laboratory",None,
               "People Associated with Institution entry for Morton C. Kahn; no specific posting dates",B),
    ]
    people,attempts=[],[]
    for row,box,pid,query,note,step,refs in ROWS:
        action=f"Review Box {box}. {step}"
        people.append(dict(person_id=pid,identity_status="ambiguous" if row!=46 else "probable",identity_evidence=note,
                           research_status="needs_identity_review",manual_review_required=True,
                           archival_review_priority="high",next_action=action))
        attempts.append(dict(key=P+f"attempt-{row}",person_id=pid,source_adapter="manual_primary_source_review",attempt_number=1,
                             started_at=DATE+"T09:27:00-05:00",completed_at=DATE+"T09:36:00-05:00",
                             query_text=f"Printed p. 238/{row}, Box {box}: {query}.",query_variant_type="name_variant_and_institutional_hold",
                             outcome="source_reviewed",sources_reviewed=1+len(refs),rejection_reasons=note,
                             research_notes=note+" Consulted: "+", ".join(P+k for k in ("index",*refs))+".",
                             next_action=action,research_agent_version=P+"v1"))
    return dict(bundle_version=P+"v1",reviewer="Before OSS case-level archival identity reviewer",
                sources=[dict(s,access_date=DATE) for s in docs],person_updates=people,research_attempts=attempts)


if __name__ == "__main__":
    bundle=build()
    EvidenceBundle.model_validate(bundle)
    OUT.write_text(json.dumps(bundle,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
