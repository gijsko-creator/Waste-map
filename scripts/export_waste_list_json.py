"""
export_waste_list_json.py - make a small JSON file with the chapter and sub-chapter names
of the EU List of Waste, so the web page can show names next to the codes.

HOW TO RUN IT
    python export_waste_list_json.py ../data/waste_list.csv ../docs/data/waste_list.json
"""
import csv
import json
import sys

src, dst = sys.argv[1], sys.argv[2]
chapters, sub_chapters = {}, {}            # two empty dictionaries: code -> name
with open(src, encoding="utf-8") as f:
    for row in csv.DictReader(f):          # DictReader gives each row as {"code": ..., "level": ..., ...}
        if row["level"] == "1":
            chapters[row["code"]] = row["description"]
        elif row["level"] == "2":
            sub_chapters[row["code"]] = row["description"]
with open(dst, "w", encoding="utf-8") as f:
    json.dump({"chapters": chapters, "sub_chapters": sub_chapters}, f, ensure_ascii=False, indent=1)
print(f"Wrote {len(chapters)} chapters and {len(sub_chapters)} sub-chapters to {dst}")
