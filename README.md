# Eurovision Ranking Model

Learning-to-rank pipeline for predicting Eurovision final rankings from historical voting patterns, past contest performance, structural contest signals, and pre-contest Google Trends data.

This README is an AI-assisted, compact English version of the project documentation. The fully written, more detailed, and fully manual narrative version is available in Turkish here: [README.tr.md](README.tr.md)

## Overview

This project treats Eurovision as a ranking problem rather than a point prediction problem.

- The model does not try to estimate exact point totals across years.
- It learns the relative order of countries within the same contest year.
- Evaluation is done with walk-forward validation to avoid temporal leakage.

The default model is `XGBRanker` with the `rank:ndcg` objective.

## Repository Structure

```text
github/
├── data/                         # raw inputs, derived datasets, and data dictionary
│   ├── raw/
│   │   ├── raw_esc_details.csv   # contest-level song and ranking data
│   │   └── raw_esc_votes.csv     # country-to-country voting records
│   ├── derived/
│   │   ├── derived_esc_song_features.csv      # country-year feature table
│   │   ├── ranking_ml_dataset.csv             # final ML-ready ranking dataset
│   │   ├── ranking_ml_predictions_2025_xgb.csv
│   │   └── ranking_ml_walk_forward_metrics.csv
│   └── data_dictionary.md        # field-level documentation
├── docs/                         # supporting documentation
│   ├── model_card.md             # model scope, metrics, caveats, intended use
│   └── unused_data.md            # excluded or intentionally unused sources
├── scripts/                      # reproducible pipeline
│   ├── build_derived_song_features.py   # raw -> derived song features
│   ├── build_ranking_ml_dataset.py      # derived features -> ML dataset
│   └── train_ranking_ml.py             # walk-forward training and prediction
├── README.md
├── README.tr.md
└── requirements.txt
```

## Data

Raw inputs:

- `data/raw/raw_esc_details.csv`
- `data/raw/raw_esc_votes.csv`

Generated datasets:

- `data/derived/derived_esc_song_features.csv`
- `data/derived/ranking_ml_dataset.csv`

Field-level documentation is available in [data/data_dictionary.md](data/data_dictionary.md).

## Feature Set

The current pipeline uses:

- historical block-vote features
- participation count in the previous 5 years
- top-10 rate in the previous 5 years
- worst recent finish in the previous 5 years
- median rank in the previous 5 and 10 years
- final qualification rate in the previous 5 and 10 years
- automatic finalist flag
- April Google Trends score
- running order buckets (`early`, `middle`, `late`)

## Getting Started

```bash
git clone <your-repository-url>
cd eurovision3/github
pip install -r requirements.txt
```

Build the feature tables:

```bash
python scripts/build_derived_song_features.py
python scripts/build_ranking_ml_dataset.py
```

Train the model and generate a target-year prediction:

```bash
python scripts/train_ranking_ml.py --target-year 2025
```

## Outputs

The training script writes:

- `data/derived/ranking_ml_walk_forward_metrics.csv`
- `data/derived/ranking_ml_predictions_<year>_xgb.csv`

## Results

The current default pipeline uses walk-forward validation over the available post-2015 contest years in the repository output.

Average reported metrics from the current `XGBRanker` pipeline:

- `Mean NDCG@10`: `0.8882`
- `Mean Precision@10`: `0.6778`
- `Mean MAE`: `5.2199`

In practical terms, this means the model places a meaningful share of the real top-10 countries inside its predicted top 10, while still making visible year-to-year mistakes. It also performs clearly above a random baseline (`Precision@10 = 0.2530`). The model is useful as a ranking experiment and a comparative feature-engineering study, not as a definitive winner-prediction system.

## Evaluation

Evaluation uses walk-forward validation.

For each target year:

- training data includes only earlier years
- the target year is held out
- rankings are evaluated within that year

Reported metrics:

- `NDCG@10`
- `Precision@10`
- `MAE`

## Documentation

- Data dictionary: [data/data_dictionary.md](data/data_dictionary.md)
- Model card: [docs/model_card.md](docs/model_card.md)
- Excluded or unused data sources: [docs/unused_data.md](docs/unused_data.md)
