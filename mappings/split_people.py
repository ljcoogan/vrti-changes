"""
This file takes people_input.csv and offices.csv and produces people.csv and officeholders.csv.

It also merges fields from the older people spreadsheet (by default `old/people_data.csv`)
so that the generated people have more data. For example, Era isn't specified for most
people in the new people data, but this script can match DIB IDs from the old spreadsheet
and use them to set era in the resulting people.csv. This is good for testing because it 
makes the people entity cards look fuller but should probably be turned off for production.
"""

import csv
import re
import sys
from collections import OrderedDict
from pathlib import Path

# Resolve paths
script_dir = Path(__file__).resolve().parent
input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else script_dir / "people_input" / "people_input.csv"
output_dir = input_path.parent.parent / "data"

people_out = output_dir / "people.csv"
officeholders_out = output_dir / "officeholders.csv"

# Columns that belong to the person (not the office-holding relationship)
# The source CSV uses "Person_ID" but we output it as "VRTI_ID".
PERSON_SOURCE_KEY = "Person_ID"
PERSON_OUTPUT_KEY = "VRTI_ID"

PERSON_COLUMNS = [
    "Normalised_Forename",
    "Normalised_Surname",
    "Forename_Variant",
    "Surname_Variant",
    "Forename_Alias",
    "Surname_Alias",
    "Soubriquet",
    "Patronymic_Matronymic",
    "Honorific",
    "Discriminator",
    "Date_of_Birth_Earliest",
    "Date_of_Birth_Latest",
    "Date_of_Death_Earliest",
    "Date_of_Death_Latest",
    "Floruit_Lower",
    "Floruit_Upper",
    "Century",
    "Gender",
    "Lineage",
    "Religion",
    "National_Identity",
    "Place_of_Residence_Text",
    "Place_of_Residence_URI",
    "Birthplace_Text",
    "Birthplace_URI",
    "Deathplace_Text",
    "Deathplace_URI",
    "Husband_UR_ID",
    "Wife_UR_ID",
    "Mother_UR_ID",
    "Father_UR_ID",
    "Mother_of_Child_UR_ID",
    "Father_of_Child_UR_ID",
    "Occupation_Controlled_Term",
    "Occupation_Free_Text",
    "Rank_Controlled_Term",
    "Rank_Free_Text",
    "Era",
    "FAST_Tropical_Terms",
    "VRTI_Tropical_Terms",
    "Citation_Text",
    "Citation_URL",
    "Original_Contributor_Text",
    "Original_Contributor_URL",
    "FAST_Personal_Names_URI",
    "Identical_Entity_URI",
    "Wikidata_URI",
    "Related_Information",
    "Oxford_Dictionary_of_National_Biography",
    "Dictionary_of_Irish_Biography",
    "External_ID",
    "Image_URI",
    "Marital_Status",
    "Comment",
]

# Backward-compatible source key aliases for columns that previously used typos.
SOURCE_KEY_ALIASES = {
    "Dictionary_of_Irish_Biography": [
        "Dictionary_of_Irish_Biography",
        "Dictionary_of_Irish_BIography",
    ]
}

# Columns for the officeholders linking table
OFFICEHOLDER_COLUMNS = [
    "VRTI_ID",
    "Person_ID",
    "Office_ID",
    "Office_Name",
    "Assumed_Active_in_Office",
    "Named_Title",
    "Office_Officeholder_ID",
    "Office_Organisation_ID",
    "Ordinal_Number",
    "Occupation_Controlled_Term",
    "Occupagion_Free_Text"
]

# These are fields used to infer Era and Century if the person doesn't have them set.
INFERENCE_DATE_FIELDS = [
    "Date_of_Birth_Earliest",
    "Date_of_Birth_Latest",
    "Date_of_Death_Earliest",
    "Date_of_Death_Latest",
    "Floruit_Lower",
    "Floruit_Upper",
    "Assumed_Active_in_Office",
]

YEAR_PATTERN = re.compile(r"(?<!\d)(\d{3,4})(?!\d)")


def read_input(path: Path):
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        raw_headers = next(reader)
        seen = {}
        headers = []
        for h in raw_headers:
            h = h.strip()
            if h in seen:
                seen[h] += 1
                headers.append(f"{h}_{seen[h]}")
            else:
                seen[h] = 0
                headers.append(h)
        rows = [dict(zip(headers, line)) for line in reader]
    return headers, rows


def build_people_and_officeholders(rows):
    people = OrderedDict()
    office_ids = OrderedDict()
    officeholder_rows = []
    for row in rows:
        pid = (row.get(PERSON_SOURCE_KEY) or "").strip()
        if not pid:
            continue
        if pid not in people:
            person = {PERSON_OUTPUT_KEY: pid}
            for col in PERSON_COLUMNS:
                aliases = SOURCE_KEY_ALIASES.get(col, [col])
                value = ""
                for key in aliases:
                    value = (row.get(key) or "").strip()
                    if value:
                        break
                person[col] = value
            people[pid] = person
            office_ids[pid] = []

        oid = (row.get("Office_ID") or "").strip()
        if oid and oid not in office_ids[pid]:
            office_ids[pid].append(oid)

        officeholder_rows.append({c: (row.get(c) or "").strip() for c in OFFICEHOLDER_COLUMNS})

    return people, office_ids, officeholder_rows


def write_people(path, people, office_ids):
    cols = [PERSON_OUTPUT_KEY] + PERSON_COLUMNS + ["Office_IDs"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for pid, person in people.items():
            row = person.copy()
            row["Office_IDs"] = ";".join(office_ids.get(pid, []))
            w.writerow(row)
    return len(people)


def write_officeholders(path, officeholder_rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=OFFICEHOLDER_COLUMNS)
        w.writeheader()
        w.writerows(officeholder_rows)
    return len(officeholder_rows)


def parse_year(value):
    if not value:
        return None
    match = YEAR_PATTERN.search(value.strip())
    if not match:
        return None
    return int(match.group(1))


def infer_century(year):
    if year is None or year <= 0:
        return ""
    century = ((year - 1) // 100) + 1
    return f"c{century}"


def infer_era(year):
    if year is None:
        return ""
    if 400 <= year <= 1499:
        return "Medieval-400-1499"
    if 1500 <= year <= 1749:
        return "Early-Modern-1500-1749"
    if 1750 <= year <= 1922:
        return "Modern-1750-1922"
    if year >= 1923:
        return "Modern-Post-1922"
    return ""


def infer_era_century(people, rows):
    inferred_centuries = 0
    inferred_eras = 0

    row_years_by_person = {}
    for row in rows:
        pid = (row.get(PERSON_SOURCE_KEY) or "").strip()
        if not pid or pid not in people:
            continue
        person_years = row_years_by_person.setdefault(pid, [])
        for field in INFERENCE_DATE_FIELDS:
            year = parse_year(row.get(field) or "")
            if year is not None:
                person_years.append(year)

    for pid, person in people.items():
        years = []
        for field in INFERENCE_DATE_FIELDS:
            year = parse_year(person.get(field) or "")
            if year is not None:
                years.append(year)
        years.extend(row_years_by_person.get(pid, []))

        if not years:
            continue

        inferred_year = max(years)

        if not person.get("Century"):
            inferred_century = infer_century(inferred_year)
            if inferred_century:
                person["Century"] = inferred_century
                inferred_centuries += 1

        if not person.get("Era"):
            inferred_era = infer_era(inferred_year)
            if inferred_era:
                person["Era"] = inferred_era
                inferred_eras += 1

    return inferred_centuries, inferred_eras


def merge_old_data(people, old_path: Path):
    if not old_path.exists():
        return 0

    allowed_old_cols = [
        "Discriminator",
        "Surname_Variant",
        "Forename_Variant",
        "Patronymics_Matronymics",
        "Lineage",
        "Forename_Alias",
        "Surname_Alias",
        "Soubriquet",
        "Honorific",
        "Country",
        "Gender",
        "Date_of_Birth_Earliest",
        "Date_of_Birth_Latest",
        "VRTI_Era",
        "Date_of_Death_Earliest",
        "Date_of_Death_Latest",
        "Century",
    ]
    old_to_target = {
        "Patronymics_Matronymics": "Patronymic_Matronymic",
        "Country": "National_Identity",
        "VRTI_Era": "Era",
    }

    updated = 0
    with open(old_path, newline="", encoding="utf-8") as f:
        rdr = csv.DictReader(f)
        for r in rdr:
            old_id = (r.get("ID") or "").strip()
            pid = None
            if old_id and old_id in people:
                pid = old_id
            if not pid:
                continue
            person = people[pid]
            changed = False
            for old_col in allowed_old_cols:
                target = old_to_target.get(old_col, old_col)
                if target not in PERSON_COLUMNS:
                    continue
                val = (r.get(old_col) or "").strip()
                if val and not person.get(target):
                    person[target] = val
                    changed = True
            if changed:
                updated += 1
    return updated


def main():
    print(f"Reading {input_path} ...")
    headers, rows = read_input(input_path)
    print(f"  {len(rows)} rows read.")
    people, office_ids, officeholder_rows = build_people_and_officeholders(rows)

    old_path = script_dir / "people_input" / "old_data.csv"
    merged = merge_old_data(people, old_path)
    if merged:
        print(f"  merged data for {merged} people from {old_path}")

    inferred_centuries, inferred_eras = infer_era_century(people, rows)
    if inferred_centuries or inferred_eras:
        print(
            "  inferred temporal fields "
            f"(Century: {inferred_centuries}, Era: {inferred_eras})"
        )

    n_people = write_people(people_out, people, office_ids)
    print(f"Wrote {n_people} unique people  → {people_out}")

    n_links = write_officeholders(officeholders_out, officeholder_rows)
    print(f"Wrote {n_links} officeholder rows → {officeholders_out}")


if __name__ == "__main__":
    main()
