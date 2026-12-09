"""
build_sites.py - turn the EU Industrial Emissions Portal download into one map file.

WHAT THIS SCRIPT DOES (in plain words)
    1. Reads three tables from the EU download:
         - the list of facilities (name, location, main activity)
         - the off-site waste transfers (tonnes of waste each facility sends away per year)
         - our own table that links each activity to a chapter of the EU List of Waste
         - the EU List of Waste itself (made by parse_waste_list.py), for the chapter names
    2. Keeps only Dutch facilities and only the most recent year with data.
    3. Adds up each facility's reported waste: hazardous / non-hazardous,
       and recovered (R) / disposed of (D).
    4. Writes everything to sites.geojson, a standard map file that the web map reads.

HOW TO RUN IT
    python build_sites.py <folder with the EU CSV files> <output folder>

NOTE: the column names below come from the EEA's description of the database
(version 11). The newest download (version 16) may name things slightly
differently; we check that when the download works and adjust here.
"""

# --- 1. Imports --------------------------------------------------------------
# An "import" loads a library: ready-made code someone else wrote.
import sys            # lets us read the folder names typed after the script name
import json           # writes the GeoJSON output (GeoJSON is just JSON with a fixed layout)
from pathlib import Path   # handles file and folder paths on Windows, Mac and Linux alike

import pandas as pd   # pandas = the standard Python library for tables ("DataFrames")


# --- 2. Settings ---------------------------------------------------------------
# Constants are written in CAPITALS by convention, so they stand out.
COUNTRY = "NL"                      # only Dutch facilities for version 1
DATA_FOLDER = Path(__file__).parent.parent / "data"
MAPPING_FILE = DATA_FOLDER / "activity_to_waste_chapter.csv"
WASTE_LIST_FILE = DATA_FOLDER / "waste_list.csv"
UNMAPPED = "Not linked to a waste list chapter"   # for activities missing from our mapping


def find_csv(folder: Path, name_part: str) -> Path:
    """Find the one CSV file in `folder` whose name contains `name_part`.

    The EU files have long names with numbers in front (e.g. '2_ProductionFacility.csv'),
    so we search by a recognisable part instead of typing the full name.
    """
    matches = sorted(folder.glob(f"*{name_part}*.csv"))
    if not matches:
        sys.exit(f"Could not find a CSV containing '{name_part}' in {folder}")
    return matches[0]


def main(input_folder: Path, output_folder: Path) -> None:
    # --- 3. Read the tables ----------------------------------------------------
    # pd.read_csv turns a CSV file into a DataFrame: a table with named columns.
    # low_memory=False tells pandas to read the whole file before guessing column types.
    facilities = pd.read_csv(find_csv(input_folder, "ProductionFacility"), low_memory=False)
    waste = pd.read_csv(find_csv(input_folder, "OffsiteWasteTransfer"), low_memory=False)
    # dtype=str keeps codes like "02" as text; read as numbers they would become 2.
    mapping = pd.read_csv(MAPPING_FILE, dtype=str).fillna("")
    waste_list = pd.read_csv(WASTE_LIST_FILE, dtype=str)
    # A "dictionary" maps a key to a value: here chapter code -> chapter name, e.g. "10" -> "Inorganic wastes ..."
    chapters = waste_list[waste_list["level"] == "1"].set_index("code")["description"].to_dict()

    # --- 4. Keep only Dutch facilities -----------------------------------------
    # facilities["countryCode"] == COUNTRY gives True/False per row;
    # putting that inside facilities[...] keeps only the True rows.
    facilities = facilities[facilities["countryCode"] == COUNTRY]

    # --- 5. Keep only the most recent reporting year ------------------------------
    # First keep the waste rows of Dutch facilities, then find the latest year among them.
    waste = waste[waste["Facility_INSPIRE_ID"].isin(facilities["Facility_INSPIRE_ID"])]
    latest_year = int(waste["reportingYear"].max())
    waste = waste[waste["reportingYear"] == latest_year]

    # --- 6. Add up the waste per facility ---------------------------------------
    # pivot_table groups rows by facility and sums the tonnes, with one column per
    # combination of hazardous/non-hazardous (HW/NONHW) and recovery/disposal (R/D).
    totals = waste.pivot_table(
        index="Facility_INSPIRE_ID",
        columns=["wasteClassificationCode", "wasteTreatmentCode"],
        values="totalWasteQuantityTNE",
        aggfunc="sum",
        fill_value=0,
    )
    # Turn the two-level column names like ("HW", "R") into simple ones like "HW_R".
    totals.columns = [f"{cls}_{treat}" for cls, treat in totals.columns]
    totals = totals.reset_index()

    # --- 7. Link each facility to a chapter of the EU List of Waste ---------------
    # A "merge" joins two tables on a shared column, like VLOOKUP in Excel.
    # how="left" keeps every facility, even if its activity is not in our mapping.
    facilities = facilities.merge(
        mapping[["activity_code", "waste_chapter", "waste_sub_chapters"]],
        left_on="mainActivityCode", right_on="activity_code", how="left",
    )
    # Activities missing from the mapping keep an empty chapter instead of disappearing.
    facilities["waste_chapter"] = facilities["waste_chapter"].fillna("")
    facilities["waste_sub_chapters"] = facilities["waste_sub_chapters"].fillna("")

    # Join the waste totals onto the facilities. how="inner" keeps only facilities
    # that reported waste, because the spec says: reported volumes only.
    sites = facilities.merge(totals, on="Facility_INSPIRE_ID", how="inner")

    # --- 8. Build the GeoJSON --------------------------------------------------
    # GeoJSON = a list of "features"; each feature has a point (lon, lat) and properties.
    tonne_columns = [c for c in totals.columns if c != "Facility_INSPIRE_ID"]
    features = []
    for _, row in sites.iterrows():          # loop over every row of the table
        features.append({
            "type": "Feature",
            # GeoJSON wants longitude first, then latitude - a classic mistake to watch for.
            "geometry": {"type": "Point",
                         "coordinates": [row["pointGeometryLon"], row["pointGeometryLat"]]},
            "properties": {
                "site_id": row["Facility_INSPIRE_ID"],
                "name": row["nameOfFeature"],
                "city": row.get("city"),
                "activity": row["mainActivityName"],
                # The chapter is what the map's checkboxes filter on.
                "waste_chapter": row["waste_chapter"],
                "waste_chapter_name": chapters.get(row["waste_chapter"], UNMAPPED),
                # Sub-chapters are more precise, e.g. "10 02" = iron and steel industry.
                # split(";") turns "10 03;10 04" into the list ["10 03", "10 04"].
                "waste_sub_chapters": [s for s in row["waste_sub_chapters"].split(";") if s],
                "year": latest_year,
                # round() keeps the file small and readable; tonnes as whole numbers.
                "tonnes": {c: round(float(row[c])) for c in tonne_columns},
                "source": "EU Industrial Emissions Portal",
            },
        })

    output_folder.mkdir(parents=True, exist_ok=True)
    out_file = output_folder / "sites.geojson"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False, indent=1)

    # --- 9. Print a short summary so we can check the result --------------------
    print(f"Year used: {latest_year}")
    print(f"Dutch facilities in the register: {len(facilities)}")
    print(f"Facilities with reported waste:   {len(sites)}  -> written to {out_file}")
    print("\nFacilities per waste list chapter:")
    print(sites["waste_chapter"].map(lambda c: f"{c} {chapters.get(c, UNMAPPED)[:60]}").value_counts().to_string())


# This line means: only run main() when the file is started directly,
# not when another script imports it. It is a standard Python pattern.
if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python build_sites.py <input folder> <output folder>")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
