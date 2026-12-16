"""Membangun graf universitas UK di Neo4j dari data/uk_universities.csv."""
import csv
import getpass
from pathlib import Path

CSV = Path(__file__).resolve().parent.parent / "data" / "uk_universities.csv"


def angka(teks, tipe=float):
    """'20.20%' -> 20.2 ; 'NA' atau kosong -> None."""
    teks = (teks or "").strip().rstrip("%").replace(",", "")
    try:
        return tipe(float(teks))
    except ValueError:
        return None


def kategori(teks):
    teks = (teks or "").strip()
    return None if teks in ("", "NA") else teks


def baca_csv():
    with CSV.open(encoding="utf-8-sig", newline="") as f:
        return [{
            "nama": r["University_name"].strip(),
            "region": kategori(r["Region"]),
            "tipe": kategori(r["Control_type"]),
            "kalender": kategori(r["Academic_Calender"]),
            "setting": kategori(r["Campus_setting"]),
            "atribut": {
                "founded_year": angka(r["Founded_year"], int),
                "motto": kategori(r["Motto"]),
                "uk_rank": angka(r["UK_rank"], int),
                "world_rank": angka(r["World_rank"], int),
                "cwur_score": angka(r["CWUR_score"]),
                "min_ielts": angka(r["Minimum_IELTS_score"]),
                "ug_fees": angka(r["UG_average_fees_(in_pounds)"]),
                "pg_fees": angka(r["PG_average_fees_(in_pounds)"]),
                "intl_students_pct": angka(r["International_students"]),
                "satisfaction_pct": angka(r["Student_satisfaction"]),
                "enrollment": kategori(r["Student_enrollment"]),
                "academic_staff": kategori(r["Academic_staff"]),
                "living_cost": angka(r["Estimated_cost_of_living_per_year_(in_pounds)"]),
                "website": kategori(r["Website"]),
            },
        } for r in csv.DictReader(f)]


QUERY = """
UNWIND $baris AS b
MERGE (u:University {name: b.nama})
SET u += b.atribut
FOREACH (x IN CASE WHEN b.region IS NULL THEN [] ELSE [b.region] END |
  MERGE (n:Region {name: x}) MERGE (u)-[:LOCATED_IN]->(n))
FOREACH (x IN CASE WHEN b.tipe IS NULL THEN [] ELSE [b.tipe] END |
  MERGE (n:ControlType {name: x}) MERGE (u)-[:HAS_TYPE]->(n))
FOREACH (x IN CASE WHEN b.kalender IS NULL THEN [] ELSE [b.kalender] END |
  MERGE (n:Calendar {name: x}) MERGE (u)-[:USES_CALENDAR]->(n))
FOREACH (x IN CASE WHEN b.setting IS NULL THEN [] ELSE [b.setting] END |
  MERGE (n:CampusSetting {name: x}) MERGE (u)-[:HAS_SETTING]->(n))
"""


def main():
    from neo4j import GraphDatabase

    baris = baca_csv()
    password = getpass.getpass("Password Neo4j: ")
    with GraphDatabase.driver("bolt://localhost:7687", auth=("neo4j", password)) as driver:
        driver.execute_query(QUERY, baris=baris)
        hasil = driver.execute_query(
            "MATCH (n) RETURN labels(n)[0] AS label, count(*) AS jumlah ORDER BY label")
        for r in hasil.records:
            print(r["label"], r["jumlah"])


if __name__ == "__main__":
    main()