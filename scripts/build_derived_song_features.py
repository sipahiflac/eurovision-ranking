"""Run with: python github/scripts/build_derived_song_features.py"""

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DETAILS_PATH = ROOT / "data" / "raw" / "raw_esc_details.csv"
VOTES_PATH = ROOT / "data" / "raw" / "raw_esc_votes.csv"
OUTPUT_PATH = ROOT / "data" / "derived" / "derived_esc_song_features.csv"


OUTPUT_COLUMNS = [
    "Year",
    "Country",
    "Rank",
    "Total_Points",
    "Stable_High_Point_Givers_Previous_6_Contests",
    "Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted",
    "Participation_Count_Previous_5_Years",
    "Top10_Rate_Previous_5_Years",
    "Worst_Recent_Finish_Previous_5_Years",
    "Median_Rank_Previous_5_Years",
    "Median_Rank_Previous_10_Years",
    "Final_Rate_Previous_5_Years",
    "Final_Rate_Previous_10_Years",
    "Running_Order_Bucket",
    "Is_Automatic_Finalist",
    "YouTube_Trend_April",
]


HOST_COUNTRY_BY_YEAR = {
    2004: "Turkey",
    2005: "Ukraine",
    2006: "Greece",
    2007: "Finland",
    2008: "Serbia",
    2009: "Russia",
    2010: "Norway",
    2011: "Germany",
    2012: "Azerbaijan",
    2013: "Sweden",
    2014: "Denmark",
    2015: "Austria",
    2016: "Sweden",
    2017: "Ukraine",
    2018: "Portugal",
    2019: "Israel",
    2021: "Netherlands",
    2022: "Italy",
    2023: "United Kingdom",
    2024: "Sweden",
    2025: "Switzerland",
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as fh:
        return list(csv.DictReader(fh))


def ratio(numerator: int, denominator: int) -> float:
    if denominator == 0:
        return 0.0
    return round(numerator / denominator, 4)


def shrunk_ratio(numerator: int, denominator: int, prior_rate: float, prior_weight: int) -> float:
    if denominator == 0:
        return round(prior_rate, 4)
    return round((numerator + prior_rate * prior_weight) / (denominator + prior_weight), 4)


def median_rank(entries: list[dict[str, str]]) -> float:
    if not entries:
        return 50.0
    ranks = sorted(int(entry["Rank"]) for entry in entries)
    middle = len(ranks) // 2
    if len(ranks) % 2 == 1:
        return float(ranks[middle])
    return round((ranks[middle - 1] + ranks[middle]) / 2, 1)


def worst_finish(entries: list[dict[str, str]]) -> int:
    if not entries:
        return 50
    return max(int(entry["Rank"]) for entry in entries)


def is_finalist(entry: dict[str, str]) -> bool:
    return int(entry["Running_Order"]) > 0


def normalized_running_order(value: str, max_running_order: int) -> float:
    running_order = int(value)
    if running_order <= 0 or max_running_order <= 0:
        return 0.0
    return round(running_order / max_running_order, 4)


def running_order_bucket(value: str, max_running_order: int) -> str:
    normalized = normalized_running_order(value, max_running_order)
    if normalized == 0.0:
        return "none"
    if normalized <= (1 / 3):
        return "early"
    if normalized <= (2 / 3):
        return "middle"
    return "late"


def automatic_finalists(year: int) -> set[str]:
    automatic = {"France", "Germany", "Spain", "United Kingdom"}
    if year >= 2011:
        automatic.add("Italy")
    host = HOST_COUNTRY_BY_YEAR.get(year)
    if host:
        automatic.add(host)
    return automatic


def trend_value(value: str) -> str:
    return value if value != "" else "0.0"


def build_high_point_years(votes: list[dict[str, str]]) -> dict[tuple[str, str], set[int]]:
    high_point_years: dict[tuple[str, str], set[int]] = {}
    for vote in votes:
        year = int(vote["Year"])
        if int(vote["Points"]) not in {8, 10, 12}:
            continue
        key = (vote["From_Country"], vote["To_Country"])
        high_point_years.setdefault(key, set()).add(year)
    return high_point_years


def stable_high_point_metrics(
    high_point_years: dict[tuple[str, str], set[int]],
    eligible_voters: set[str],
    prior_participation_years: list[int],
    country: str,
) -> tuple[int, float]:
    count = 0
    weighted_score = 0.0
    ordered_years = prior_participation_years[-6:]
    relevant_years = set(ordered_years)
    recency_weights = {
        contest_year: round(2.718281828459045 ** (-0.5 * offset), 6)
        for offset, contest_year in enumerate(reversed(ordered_years))
    }
    for (from_country, to_country), years in high_point_years.items():
        if to_country != country or from_country not in eligible_voters:
            continue
        used_years = sorted(years & relevant_years)
        if len(used_years) >= 4:
            count += 1
            weighted_score += sum(recency_weights[contest_year] for contest_year in used_years)
    return count, round(weighted_score, 4)


def historical_prior_rates(details: list[dict[str, str]], target_year: int) -> tuple[float, float]:
    previous_rows = [row for row in details if int(row["Year"]) < target_year]
    if not previous_rows:
        return 0.25, 0.65
    top10_rate = ratio(sum(int(row["Rank"]) <= 10 for row in previous_rows), len(previous_rows))
    final_rate = ratio(sum(is_finalist(row) for row in previous_rows), len(previous_rows))
    return top10_rate, final_rate


def build_rows() -> list[dict[str, str | int | float]]:
    details = read_csv(DETAILS_PATH)
    vote_rows = read_csv(VOTES_PATH)
    high_point_years = build_high_point_years(vote_rows)

    max_running_order_by_year = {}
    countries_by_year: dict[int, set[str]] = {}
    for row in details:
        year = int(row["Year"])
        countries_by_year.setdefault(year, set()).add(row["Country"])
        max_running_order_by_year[year] = max(
            max_running_order_by_year.get(year, 0),
            int(row["Running_Order"]),
        )

    history_by_country: dict[str, list[dict[str, str]]] = {}
    for row in details:
        history_by_country.setdefault(row["Country"], []).append(row)
    for country_history in history_by_country.values():
        country_history.sort(key=lambda item: int(item["Year"]))

    output_rows = []
    for row in sorted(details, key=lambda item: (int(item["Year"]), item["Country"])):
        year = int(row["Year"])
        country = row["Country"]
        previous_entries = [
            entry for entry in history_by_country[country] if int(entry["Year"]) < year
        ]
        previous_5_year_entries = [
            entry for entry in previous_entries if int(entry["Year"]) >= year - 5
        ]
        previous_10_year_entries = [
            entry for entry in previous_entries if int(entry["Year"]) >= year - 10
        ]
        prior_top10_rate, prior_final_rate = historical_prior_rates(details, year)

        previous_5_year_top10_count = sum(
            int(entry["Rank"]) <= 10 for entry in previous_5_year_entries
        )
        previous_10_year_final_count = sum(is_finalist(entry) for entry in previous_10_year_entries)
        previous_5_year_final_count = sum(is_finalist(entry) for entry in previous_5_year_entries)

        stable_giver_count, stable_giver_weighted = stable_high_point_metrics(
            high_point_years,
            countries_by_year.get(year, set()),
            [int(entry["Year"]) for entry in previous_entries],
            country,
        )

        output_rows.append(
            {
                "Year": year,
                "Country": country,
                "Rank": row["Rank"],
                "Total_Points": row["Total_Points"],
                "Stable_High_Point_Givers_Previous_6_Contests": stable_giver_count,
                "Stable_High_Point_Givers_Previous_6_Contests_ExpWeighted": stable_giver_weighted,
                "Participation_Count_Previous_5_Years": len(previous_5_year_entries),
                "Top10_Rate_Previous_5_Years": shrunk_ratio(
                    previous_5_year_top10_count,
                    len(previous_5_year_entries),
                    prior_top10_rate,
                    prior_weight=3,
                ),
                "Worst_Recent_Finish_Previous_5_Years": worst_finish(previous_5_year_entries),
                "Median_Rank_Previous_5_Years": median_rank(previous_5_year_entries),
                "Median_Rank_Previous_10_Years": median_rank(previous_10_year_entries),
                "Final_Rate_Previous_5_Years": shrunk_ratio(
                    previous_5_year_final_count,
                    len(previous_5_year_entries),
                    prior_final_rate,
                    prior_weight=3,
                ),
                "Final_Rate_Previous_10_Years": shrunk_ratio(
                    previous_10_year_final_count,
                    len(previous_10_year_entries),
                    prior_final_rate,
                    prior_weight=5,
                ),
                "Running_Order_Bucket": running_order_bucket(
                    row["Running_Order"],
                    max_running_order_by_year[year],
                ),
                "Is_Automatic_Finalist": int(country in automatic_finalists(year)),
                "YouTube_Trend_April": trend_value(row["YouTube_Trend_April"]),
            }
        )
    return output_rows


def main() -> None:
    rows = build_rows()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=OUTPUT_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
