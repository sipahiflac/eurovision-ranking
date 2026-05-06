"""Run with: python github/scripts/train_ranking_ml.py --target-year 2025"""

import argparse
import csv
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMRanker
from sklearn.metrics import ndcg_score
from xgboost import XGBRanker


ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "derived" / "ranking_ml_dataset.csv"
METRICS_PATH = ROOT / "data" / "derived" / "ranking_ml_walk_forward_metrics.csv"
MIN_TRAIN_YEARS = 5
MIN_EVAL_YEAR = 2016
DEFAULT_MODEL_TYPE = "xgb"


TARGET_COLUMNS = {"Relevance_Label", "Rank_Target", "Total_Points_Target"}
ID_COLUMNS = {"Group_Year", "Country"}


def ensure_dataset_exists() -> None:
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_derived_song_features.py")], check=True)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_ranking_ml_dataset.py")], check=True)


def load_dataset() -> pd.DataFrame:
    ensure_dataset_exists()
    data = pd.read_csv(DATA_PATH)
    required_columns = ID_COLUMNS | TARGET_COLUMNS
    missing_columns = sorted(required_columns - set(data.columns))
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    return data


def feature_columns(data: pd.DataFrame) -> list[str]:
    columns = [column for column in data.columns if column.startswith("Feature_")]
    if not columns:
        raise ValueError("No Feature_ columns found.")
    blocked = sorted((TARGET_COLUMNS | ID_COLUMNS) & set(columns))
    if blocked:
        raise ValueError(f"Leak-prone columns are marked as features: {blocked}")
    return columns


def filter_features(features: list[str], exclude_running_order: bool = False) -> list[str]:
    blocked_features = {"Feature_Stable_High_Point_Score_Previous_6_Contests"}
    filtered = [feature for feature in features if feature not in blocked_features]
    if exclude_running_order:
        return [
            feature for feature in filtered if not feature.startswith("Feature_Running_Order_")
        ]
    return filtered


def make_model(model_type: str):
    if model_type == "lgbm":
        return LGBMRanker(
            objective="lambdarank",
            metric="ndcg",
            label_gain=list(range(64)),
            n_estimators=300,
            learning_rate=0.04,
            num_leaves=15,
            min_child_samples=5,
            subsample=0.9,
            colsample_bytree=0.9,
            reg_lambda=1.0,
            random_state=42,
            verbosity=-1,
        )
    return XGBRanker(
        objective="rank:ndcg",
        eval_metric="ndcg@10",
        ndcg_exp_gain=False,
        n_estimators=250,
        learning_rate=0.04,
        max_depth=3,
        min_child_weight=2,
        subsample=0.9,
        colsample_bytree=0.9,
        reg_lambda=1.0,
        random_state=42,
        n_jobs=1,
    )


def sorted_by_group(data: pd.DataFrame) -> pd.DataFrame:
    return data.sort_values(["Group_Year", "Country"]).reset_index(drop=True)


def group_sizes(data: pd.DataFrame) -> list[int]:
    return data.groupby("Group_Year", sort=False).size().to_list()


def top_k_precision(frame: pd.DataFrame, k: int = 10) -> float:
    top_predictions = frame.sort_values("Predicted_Score", ascending=False).head(k)
    return float((top_predictions["Rank_Target"] <= k).mean())


def ranking_mae(frame: pd.DataFrame) -> float:
    return float(np.abs(frame["Predicted_Rank"] - frame["Rank_Target"]).mean())


def fit_model(model, train_data: pd.DataFrame, features: list[str]) -> None:
    fit_kwargs = {
        "X": train_data[features],
        "y": train_data["Relevance_Label"],
        "group": group_sizes(train_data),
    }
    if not isinstance(model, LGBMRanker):
        fit_kwargs["verbose"] = False
    model.fit(**fit_kwargs)


def evaluate_year(
    data: pd.DataFrame,
    features: list[str],
    train_years: list[int],
    test_year: int,
    model_type: str,
) -> dict[str, int | float]:
    train_data = sorted_by_group(data[data["Group_Year"].isin(train_years)])
    test_data = sorted_by_group(data[data["Group_Year"] == test_year]).copy()
    model = make_model(model_type)
    fit_model(model, train_data, features)
    test_data["Predicted_Score"] = model.predict(test_data[features])
    test_data["Predicted_Rank"] = (
        test_data["Predicted_Score"].rank(ascending=False, method="first").astype(int)
    )

    ndcg_at_10 = ndcg_score(
        [test_data["Relevance_Label"].to_numpy()],
        [test_data["Predicted_Score"].to_numpy()],
        k=10,
    )
    precision_at_10 = top_k_precision(test_data, k=10)
    winner_prediction = test_data.sort_values("Predicted_Score", ascending=False).iloc[0]
    return {
        "Test_Year": test_year,
        "Train_Start_Year": min(train_years),
        "Train_End_Year": max(train_years),
        "Train_Row_Count": int(len(train_data)),
        "Test_Row_Count": int(len(test_data)),
        "NDCG_At_10": round(float(ndcg_at_10), 4),
        "Precision_At_10": round(precision_at_10, 4),
        "MAE": round(ranking_mae(test_data), 4),
        "Predicted_Winner": winner_prediction["Country"],
        "Predicted_Winner_Actual_Rank": int(winner_prediction["Rank_Target"]),
    }


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def train_and_predict_year(
    data: pd.DataFrame,
    features: list[str],
    target_year: int,
    model_type: str,
) -> pd.DataFrame:
    if target_year not in set(data["Group_Year"]):
        raise ValueError(f"Target year {target_year} is not in the dataset.")

    train_data = sorted_by_group(data[data["Group_Year"] < target_year])
    prediction_data = sorted_by_group(data[data["Group_Year"] == target_year]).copy()
    if train_data["Group_Year"].nunique() < MIN_TRAIN_YEARS:
        raise ValueError(f"Target year {target_year} does not have enough prior training years.")

    model = make_model(model_type)
    fit_model(model, train_data, features)
    prediction_data["Predicted_Score"] = model.predict(prediction_data[features])
    prediction_data["Predicted_Rank"] = (
        prediction_data["Predicted_Score"].rank(ascending=False, method="first").astype(int)
    )

    columns = [
        "Group_Year",
        "Predicted_Rank",
        "Country",
        "Predicted_Score",
        "Rank_Target",
        "Total_Points_Target",
    ] + features
    return prediction_data.sort_values("Predicted_Rank")[columns]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--target-year", type=int, default=None)
    parser.add_argument("--exclude-running-order", action="store_true")
    parser.add_argument("--model", choices=["xgb", "lgbm"], default=DEFAULT_MODEL_TYPE)
    args = parser.parse_args()

    data = load_dataset()
    features = filter_features(
        feature_columns(data),
        exclude_running_order=args.exclude_running_order,
    )
    years = sorted(int(year) for year in data["Group_Year"].unique())
    target_year = args.target_year or max(years)

    metrics = []
    for index, test_year in enumerate(years):
        train_years = [year for year in years[:index] if year < test_year]
        if len(train_years) < MIN_TRAIN_YEARS or test_year < MIN_EVAL_YEAR:
            continue
        metrics.append(evaluate_year(data, features, train_years, test_year, args.model))

    if not metrics:
        raise ValueError("Not enough years for walk-forward validation.")

    write_csv(METRICS_PATH, metrics, list(metrics[0]))

    predictions = train_and_predict_year(data, features, target_year, args.model)
    suffix = "_no_running_order" if args.exclude_running_order else ""
    model_suffix = f"_{args.model}"
    predictions_path = (
        ROOT / "data" / "derived" / f"ranking_ml_predictions_{target_year}{suffix}{model_suffix}.csv"
    )
    predictions.to_csv(predictions_path, index=False)

    summary = {
        "target_year": int(predictions["Group_Year"].iloc[0]),
        "model": args.model,
        "feature_columns": features,
        "mean_ndcg_at_10": round(float(np.mean([row["NDCG_At_10"] for row in metrics])), 4),
        "mean_precision_at_10": round(float(np.mean([row["Precision_At_10"] for row in metrics])), 4),
        "mean_mae": round(float(np.mean([row["MAE"] for row in metrics])), 4),
        "metrics_path": str(METRICS_PATH),
        "predictions_path": str(predictions_path),
        "top_10": predictions.head(10)[
            ["Predicted_Rank", "Country", "Predicted_Score", "Rank_Target", "Total_Points_Target"]
        ].to_dict("records"),
    }
    print(summary)


if __name__ == "__main__":
    main()
