"""Run with: python github/scripts/build_ranking_ml_dataset.py"""

import csv
from pathlib import Path

from build_derived_song_features import OUTPUT_PATH as DERIVED_PATH
from build_derived_song_features import build_rows


ROOT = Path(__file__).resolve().parent.parent
ML_OUTPUT_PATH = ROOT / "data" / "derived" / "ranking_ml_dataset.csv"


ML_BASE_COLUMNS = [
    "Group_Year",
    "Country",
    "Relevance_Label",
    "Rank_Target",
    "Total_Points_Target",
    "Feature_Stable_High_Point_Givers_Previous_6_Contests",
    "Feature_Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted",
    "Feature_Participation_Count_Previous_5_Years",
    "Feature_Top10_Rate_Previous_5_Years",
    "Feature_Worst_Recent_Finish_Previous_5_Years",
    "Feature_Median_Rank_Previous_5_Years",
    "Feature_Median_Rank_Previous_10_Years",
    "Feature_Final_Rate_Previous_5_Years",
    "Feature_Final_Rate_Previous_10_Years",
    "Feature_Is_Automatic_Finalist",
    "Feature_YouTube_Trend_April",
]


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def make_ml_rows(rows: list[dict[str, str]]) -> tuple[list[str], list[dict[str, str | int | float]]]:
    running_order_bucket_columns = [
        "Feature_Running_Order_Bucket_Early",
        "Feature_Running_Order_Bucket_Middle",
        "Feature_Running_Order_Bucket_Late",
    ]

    year_max_rank = {}
    for row in rows:
        year = int(row["Year"])
        rank = int(row["Rank"])
        year_max_rank[year] = max(year_max_rank.get(year, rank), rank)

    ml_rows = []
    for row in rows:
        year = int(row["Year"])
        rank = int(row["Rank"])
        ml_row: dict[str, str | int | float] = {
            "Group_Year": year,
            "Country": row["Country"],
            "Relevance_Label": year_max_rank[year] - rank + 1,
            "Rank_Target": rank,
            "Total_Points_Target": int(row["Total_Points"]),
            "Feature_Stable_High_Point_Givers_Previous_6_Contests": row[
                "Stable_High_Point_Givers_Previous_6_Contests"
            ],
            "Feature_Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted": row[
                "Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted"
            ],
            "Feature_Participation_Count_Previous_5_Years": row[
                "Participation_Count_Previous_5_Years"
            ],
            "Feature_Top10_Rate_Previous_5_Years": row["Top10_Rate_Previous_5_Years"],
            "Feature_Worst_Recent_Finish_Previous_5_Years": row[
                "Worst_Recent_Finish_Previous_5_Years"
            ],
            "Feature_Median_Rank_Previous_5_Years": row["Median_Rank_Previous_5_Years"],
            "Feature_Median_Rank_Previous_10_Years": row["Median_Rank_Previous_10_Years"],
            "Feature_Final_Rate_Previous_5_Years": row["Final_Rate_Previous_5_Years"],
            "Feature_Final_Rate_Previous_10_Years": row["Final_Rate_Previous_10_Years"],
            "Feature_Is_Automatic_Finalist": row["Is_Automatic_Finalist"],
            "Feature_YouTube_Trend_April": row["YouTube_Trend_April"],
        }
        bucket = row["Running_Order_Bucket"]
        ml_row["Feature_Running_Order_Bucket_Early"] = int(bucket == "early")
        ml_row["Feature_Running_Order_Bucket_Middle"] = int(bucket == "middle")
        ml_row["Feature_Running_Order_Bucket_Late"] = int(bucket == "late")
        ml_rows.append(ml_row)

    return ML_BASE_COLUMNS + running_order_bucket_columns, ml_rows


def main() -> None:
    if DERIVED_PATH.exists():
        rows = read_csv(DERIVED_PATH)
    else:
        rows = build_rows()

    ml_columns, ml_rows = make_ml_rows(rows)
    ML_OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with ML_OUTPUT_PATH.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=ml_columns)
        writer.writeheader()
        writer.writerows(ml_rows)


if __name__ == "__main__":
    main()
