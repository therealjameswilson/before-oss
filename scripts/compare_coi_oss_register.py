"""Generate a private candidate sheet for the complete seven-page COI/OSS roster.

This is a discovery tool, not an identity or publication decision. No salaries,
street addresses, service identifiers or persons outside the immutable OSS index
are exported as part of an index profile.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import csv
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import unicodedata


FIELDS = ("year", "pdf_image", "printed_page", "listed_name", "unit", "title", "legal_residence")
PAGE_COUNTS = {(1942,229,213):6,(1942,230,214):19,(1942,231,215):3,
               (1943,318,301):24,(1943,319,302):10,(1944,316,298):21,(1944,317,299):8}
LEADING_ROLE = re.compile(r"^(?:brig\.?\s+gen\.?|lt\.?\s+(?:col\.?|comdr\.?|commander)|"
                          r"lt\.?\s*\(j\.\s*g\.\)|col\.?|capt\.?|maj\.?|gen\.?|"
                          r"commander|ensign|lt\.?|dr\.?)\s+", re.I)
SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}
ABBR = {"wm":"william"}


def name_parts(value):
    plain = unicodedata.normalize("NFKD", value)
    text = "".join(c for c in plain if not unicodedata.combining(c))
    bits = [ABBR.get(t,t) for t in re.findall(r"[a-z]+",LEADING_ROLE.sub("",text).casefold())]
    suffix = bits.pop() if bits and bits[-1] in SUFFIXES else None
    return (tuple(bits), suffix)


def same_initial_or_word(a,b):
    return a==b or (min(len(a),len(b))==1 and a[0]==b[0])


def locally_compatible(a,b):
    parts,suffix=a; other,other_suffix=b
    if min(len(parts),len(other)) < 2 or parts[-1]!=other[-1]:
        return False
    if suffix and other_suffix and suffix!=other_suffix:
        return False
    # Common surname or initials only can yield many candidates. None of
    # these checks is evidence that a candidate is the same person.
    return all(same_initial_or_word(x,y) for x,y in zip(parts[:-1],other[:-1]))


def compare(roster, database):
    with roster.open(newline="",encoding="utf-8") as fh:
        reader=csv.DictReader(fh)
        if tuple(reader.fieldnames or ())!=FIELDS:
            raise ValueError("Unexpected official-roster worksheet columns")
        rows=list(reader)
    counts=Counter(tuple(int(row[k]) for k in FIELDS[:3]) for row in rows)
    if counts!=PAGE_COUNTS or len({tuple(row.values()) for row in rows})!=len(rows):
        raise ValueError("Roster does not preserve all 91 distinct role observations")
    by_surname=defaultdict(list)
    with closing(sqlite3.connect(database.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
        for page,position,name,grade,box,pid in db.execute("""SELECT s.source_page,s.source_row_number,s.display_name,
                        s.rank_raw,s.box_number,l.person_id FROM source_records s JOIN person_source_links l USING(source_record_id)"""):
            parts=name_parts(name)
            if len(parts[0])>=2:
                by_surname[parts[0][-1]].append((parts,page,position,name,grade,box,pid))
    outcomes=[]
    for row in rows:
        parts=name_parts(row["listed_name"])
        if len(parts[0]) < 2:
            raise ValueError("Invalid roster name")
        pool=by_surname[parts[0][-1]]
        hits=[dict(source_page=p,source_row=r,index_display_name=n,indexed_grade=g,box=b,person_id=i)
              for a,p,r,n,g,b,i in pool if locally_compatible(a,parts)]
        disposition=("one_name_candidate" if len(hits)==1 else "multiple_name_candidates" if hits else "no_literal_candidate")
        outcomes.append(dict(row,discovery_status=disposition,candidates=hits))
    return outcomes


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("roster","database","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--next-pass-after-bundle",type=Path,
        help="Keep unmatched observations and mark candidates not included in the selected private evidence bundle.")
    a=parser.parse_args()
    rows=compare(a.roster,a.database)
    if a.next_pass_after_bundle:
        bundle=json.loads(a.next_pass_after_bundle.read_text(encoding="utf-8"))
        reviewed={attempt["person_id"] for attempt in bundle["research_attempts"]}
        indexed={candidate["person_id"] for row in rows for candidate in row["candidates"]}
        if not reviewed or not reviewed <= indexed:
            raise ValueError("The selected evidence bundle must be limited to this roster crosswalk")
        for row in rows:
            row["unreviewed_candidates"]=[candidate for candidate in row["candidates"]
                                           if candidate["person_id"] not in reviewed]
        # Keep the original candidate sets on retained observations: filtering
        # a prior review out does not promote a rival to sole identity match.
        rows=[row for row in rows if not row["candidates"] or row["unreviewed_candidates"]]
    with a.output.open("x",encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row,ensure_ascii=False)+"\n")
    print(json.dumps(dict(rows=len(rows),discovery=Counter(r["discovery_status"] for r in rows),
                          private_output_sha256=hashlib.sha256(a.output.read_bytes()).hexdigest()),sort_keys=True))


if __name__=="__main__":
    main()
