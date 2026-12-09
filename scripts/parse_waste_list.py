"""
parse_waste_list.py - turn the EU List of Waste into a table (waste_list.csv).

SOURCE
    The current consolidated List of Waste: Commission Decision 2000/532/EC,
    as amended by Decision 2014/955/EU, consolidated text of 1 June 2015:
    https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:02000D0532-20150601

    The text was copied from that page into data/waste_list_source_eurlex_2015.txt,
    one line per code in the form   code|description   (for example "10 02 02|unprocessed slag").
    A checksum (SHA-256) of the copy was compared with the live page, and they matched.

THE THREE LEVELS
    chapter      2 digits   e.g. 10        "Wastes from thermal processes"
    sub-chapter  4 digits   e.g. 10 02     "wastes from the iron and steel industry"
    entry        6 digits   e.g. 10 02 02  "unprocessed slag"
    An asterisk after an entry code (e.g. 01 03 04*) means the waste is hazardous.

HOW TO RUN IT
    python parse_waste_list.py ../data/waste_list_source_eurlex_2015.txt ../data/waste_list.csv
"""
import csv
import sys


def parse(lines):
    rows = []
    for line in lines:
        line = line.strip()
        if not line:
            continue                                   # skip empty lines
        # split("|", 1) cuts the line at the first "|" only: code on the left, description on the right.
        code, description = line.split("|", 1)
        hazardous = code.endswith("*")                 # True when the code ends with an asterisk
        code = code.rstrip("*")                        # remove the asterisk from the code itself
        level = len(code.split())                      # "10" -> 1, "10 02" -> 2, "10 02 02" -> 3
        if level == 1:
            # Chapter titles are in CAPITALS on the EUR-Lex page; make them readable,
            # but keep abbreviations such as (MFSU) in capitals.
            description = description.capitalize().replace("(mfsu)", "(MFSU)")
        else:
            # Entries start with a lower-case letter on EUR-Lex; give them a capital for display.
            description = description[0].upper() + description[1:]
        rows.append({
            "code": code,
            "level": level,
            "hazardous": hazardous,
            "chapter": code[:2],                       # the first two digits
            "sub_chapter": code[:5] if level > 1 else "",   # the first five characters, e.g. "10 02"
            "description": description,
        })
    return rows


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    with open(src, encoding="utf-8") as f:
        rows = parse(f)
    with open(dst, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["code", "level", "hazardous", "chapter", "sub_chapter", "description"])
        writer.writeheader()
        writer.writerows(rows)
    counts = {lvl: sum(r["level"] == lvl for r in rows) for lvl in (1, 2, 3)}
    print(f"{counts[1]} chapters, {counts[2]} sub-chapters, {counts[3]} entries "
          f"({sum(r['hazardous'] for r in rows)} hazardous)")
